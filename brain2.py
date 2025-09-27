# Improved LangGraph workflow with resilient LLM handling and proper error recovery
import os
from dotenv import load_dotenv
from typing import TypedDict, List, Dict, Any, Optional
from serpapi import GoogleSearch
from tavily import TavilyClient
import logging
import spacy
import numpy as np
import time
import asyncio
import aiohttp
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from sklearn.metrics.pairwise import cosine_similarity
import re
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.core.embeddings import BaseEmbedding
from langchain_core.runnables import RunnableLambda
from langgraph.graph import StateGraph, START, END
import asyncio
from asyncio import Semaphore
import backoff
import requests
import json
from ollama import AsyncClient

class Smart_Validator():
    def __init__(self, temp, num_predict):
        self.qwen = Qwen(temperature=temp, num_predict=num_predict)
        self.llama = Llama(temperature=temp, num_predict=num_predict)
        self.bert_model = None
        self.second_embedder = None
        self.nlp=spacy.load("en_core_web_lg")
        self.conflict_quiz = None
        self.suspect_result = None
        
    async def validate_against_res(self, question, result):
        self.conflict_quiz = question
        self.suspect_result = result
        

load_dotenv()
SERP_KEY = os.getenv("SERP_API_KEY")
TAVILY_KEY = os.getenv("TAVILY_API_KEY")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not SERP_KEY:
    raise Exception("SERP API key is not provided!")
elif not TAVILY_KEY:
    raise Exception("TAVILY API key is not provided!")
elif not GEMINI_KEY:
    raise Exception("GEMINI KEY not set")
elif not OPENAI_API_KEY:
    raise Exception("OPENAI API KEY not set")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def run_gemma(user_input: str) -> str:
    """Run Gemma operation using the official Ollama AsyncClient."""
    try:
        client = AsyncClient()
        response = await client.generate(
            model="gemma3",
            prompt=user_input,
            options={
                "temperature": 0.7,
                "num_predict": 2000
            }
        )
        return response.get("response", "")
    except Exception as e:
        logger.error(f"Gemma operation failed: {e}")
        raise

# Rate limiting semaphores
RATE_LIMIT_SEMAPHORE = Semaphore(3)  # Max 3 concurrent operations
OPENAI_SEMAPHORE = Semaphore(1)  # OpenAI rate limiting (only for GPT calls)
SEARCH_SEMAPHORE = Semaphore(2)  # Search API rate limiting

# Async Gemini Client - Based on your working CallGemini module
class AsyncGeminiClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
        self.headers = {
            "Content-Type": "application/json",
        }
        
    async def generate_content(self, prompt: str, max_retries: int = 3) -> str:
        """Generate content with async requests and retry logic"""
        data = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 1024,
            },
        }
        
        for attempt in range(max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    url = f"{self.api_url}?key={self.api_key}"
                    async with session.post(url, headers=self.headers, json=data) as response:
                        if response.status == 200:
                            response_json = await response.json()
                            logger.info(f"Gemini response (attempt {attempt + 1}): {response_json}")
                            
                            # Extract text from response
                            try:
                                return response_json["candidates"][0]["content"]["parts"][0]["text"]
                            except (KeyError, IndexError) as e:
                                logger.error(f"Error parsing Gemini response: {e}")
                                return f"Gemini response parsing error: {e}"
                                
                        elif response.status == 429:  # Rate limit
                            wait_time = (2 ** attempt) + 1
                            logger.warning(f"Gemini rate limited, waiting {wait_time}s (attempt {attempt + 1})")
                            await asyncio.sleep(wait_time)
                            continue
                        else:
                            error_text = await response.text()
                            logger.error(f"Gemini API error {response.status}: {error_text}")
                            if attempt == max_retries - 1:
                                return f"Gemini API error after {max_retries} attempts: {response.status}"
                            
            except asyncio.TimeoutError:
                logger.warning(f"Gemini timeout (attempt {attempt + 1})")
                if attempt == max_retries - 1:
                    return "Gemini timeout after maximum retries"
                await asyncio.sleep(2 ** attempt)
                
            except Exception as e:
                logger.error(f"Gemini request failed (attempt {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    return f"Gemini failed after {max_retries} attempts: {str(e)}"
                await asyncio.sleep(2 ** attempt)
        
        return "Gemini failed after all retry attempts"

# Initialize spaCy model for embeddings
try:
    nlp = spacy.load("en_core_web_lg")  # Use large model for better embeddings
    logger.info("spaCy model loaded successfully")
except OSError:
    try:
        nlp = spacy.load("en_core_web_md")  # Fallback to medium model
        logger.info("spaCy medium model loaded successfully")
    except OSError:
        nlp = spacy.load("en_core_web_sm")  # Fallback to small model
        logger.warning("Using spaCy small model - embeddings may be less accurate")

# Custom LlamaIndex embedding using spaCy
class SpacyLlamaEmbedding(BaseEmbedding):
    """Custom LlamaIndex embedding using spaCy instead of OpenAI"""
    
    nlp: Any = None
    
    def __init__(self, nlp_model, **kwargs):
        super().__init__(**kwargs)
        object.__setattr__(self, 'nlp', nlp_model)
    
    def _get_query_embedding(self, query: str) -> List[float]:
        """Get embedding for a single query"""
        doc = self.nlp(query)
        if doc.has_vector:
            return doc.vector.tolist()
        else:
            vectors = [token.vector for token in doc if token.has_vector]
            if vectors:
                return np.mean(vectors, axis=0).tolist()
            else:
                return np.zeros(self.nlp.vocab.vectors_length).tolist()
    
    def _get_text_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text"""
        return self._get_query_embedding(text)
    
    def _get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts"""
        return [self._get_text_embedding(text) for text in texts]
    
    async def _aget_query_embedding(self, query: str) -> List[float]:
        """Async version of get_query_embedding"""
        return await asyncio.to_thread(self._get_query_embedding, query)
    
    async def _aget_text_embedding(self, text: str) -> List[float]:
        """Async version of get_text_embedding"""
        return await asyncio.to_thread(self._get_text_embedding, text)
    
    class Config:
        arbitrary_types_allowed = True

# Configure LlamaIndex to use spaCy embeddings instead of OpenAI
spacy_embedding = SpacyLlamaEmbedding(nlp)
Settings.embed_model = spacy_embedding

# Initialize components with error handling
try:
    documents = SimpleDirectoryReader("./data").load_data()
    index = VectorStoreIndex.from_documents(documents)
    query_engine = index.as_query_engine(similarity_top_k=3)
    logger.info("LlamaIndex initialized successfully with spaCy embeddings")
except Exception as e:
    logger.warning(f"LlamaIndex initialization failed: {e}")
    query_engine = None

# Fixed health keywords
health_keywords = {
    "symptoms", "disease", "treatment", "medicine", "doctor", "hospital", "health",
    "pain", "fever", "headache", "medication", "diagnosis", "therapy", "wellness"
}

class GraphOneState(TypedDict):
    input: str
    gpt_response: str
    gemma_response: str  
    gemini_response: str
    serp_api_results: List[Any]
    tavily_results: List[Any]
    llama_index_results: Any
    status: List[Dict[str, Any]]
    aggregate_results: List[Any]
    errors: List[Dict[str, str]]
    llm_successes: List[str]  # Track which LLMs succeeded

class SpacyEmbedder:
    """Fast, local embeddings using spaCy - no API calls needed"""
    def __init__(self, nlp_model):
        self.nlp = nlp_model
    
    def embed_query(self, text: str) -> np.ndarray:
        """Get embedding vector for text using spaCy"""
        doc = self.nlp(text)
        if doc.has_vector:
            return doc.vector
        else:
            vectors = [token.vector for token in doc if token.has_vector]
            if vectors:
                return np.mean(vectors, axis=0)
            else:
                return np.zeros(self.nlp.vocab.vectors_length)
    
    async def embed_query_async(self, text: str) -> np.ndarray:
        """Async wrapper for embedding"""
        return await asyncio.to_thread(self.embed_query, text)

class AdvancedSpacyComparator:
    """Enhanced version with better performance"""
    def __init__(self, nlp_model, health_keywords, threshold: float = 0.7):
        self.nlp = nlp_model
        self.health_keywords = health_keywords
        self.threshold = threshold
        
    def compare_texts(self, text1: str, text2: str) -> Dict[str, float]:
        """Compare two texts using multiple similarity metrics"""
        doc1 = self.nlp(text1.lower())
        doc2 = self.nlp(text2.lower())
        
        results = {}
        start_time = time.time()
        
        # Extract features
        lemmas1 = {token.lemma_ for token in doc1 if not token.is_stop and not token.is_punct and len(token.lemma_) > 2}
        lemmas2 = {token.lemma_ for token in doc2 if not token.is_stop and not token.is_punct and len(token.lemma_) > 2}
        
        # Calculate similarities
        intersection_lemmas = len(lemmas1.intersection(lemmas2))
        union_lemmas = len(lemmas1.union(lemmas2))
        jaccard_similarity = intersection_lemmas / union_lemmas if union_lemmas > 0 else 0
        
        # Semantic similarity using spaCy
        semantic_similarity = doc1.similarity(doc2) if doc1.has_vector and doc2.has_vector else 0.0
        
        # Medical keyword overlap
        medical_overlap1 = lemmas1.intersection(self.health_keywords)
        medical_overlap2 = lemmas2.intersection(self.health_keywords)
        medical_boost = len(medical_overlap1.intersection(medical_overlap2)) / max(len(self.health_keywords), 1)
        
        # Combined score
        combined_score = (
            semantic_similarity * 0.5 +
            jaccard_similarity * 0.3 +
            medical_boost * 0.2
        )
        
        combined_score = min(combined_score, 1.0)
        
        results.update({
            'jaccard_similarity': jaccard_similarity,
            'semantic_similarity': semantic_similarity,
            'medical_boost': medical_boost,
            'combined_final_score': combined_score,
            'processing_time': time.time() - start_time
        })
        
        # Assessment
        if combined_score >= self.threshold:
            results['combined_assessment'] = "High Similarity"
        elif combined_score >= self.threshold * 0.6:
            results['combined_assessment'] = "Moderate Similarity"
        else:
            results['combined_assessment'] = "Low Similarity"
        
        return results

# Initialize components
embedder = SpacyEmbedder(nlp)
text_comparator = AdvancedSpacyComparator(nlp, health_keywords)
gemini_client = AsyncGeminiClient(GEMINI_KEY)

def split_into_sentences(text: str) -> List[str]:
    return re.split(r'(?<=[.!?])\s+', text.strip())

class SerpApiSearch:
    def __init__(self, as_sitesearch: str = "healthline.com", num_results: int = 10, 
                 api_key: str = SERP_KEY, location: str = "Kenya"):
        self.api_key = api_key
        self.num_results = num_results
        self.as_sitesearch = as_sitesearch
        self.location = location
        
    async def search_query(self, query: str) -> Dict[str, Any]:
        async with SEARCH_SEMAPHORE:
            params = {
                "api_key": self.api_key,
                "engine": "google",
                "q": query,
                "location": self.location,
                "google_domain": "google.com",
                "as_sitesearch": self.as_sitesearch,
                "num": self.num_results,
                "gl": "us",
                "hl": "en"
            }

            search = GoogleSearch(params)
            return await asyncio.to_thread(search.get_dict)

class TavilyApiSearch:
    def __init__(self, api_key: str = TAVILY_KEY):
        self.api_key = api_key
        self.tavily_client = TavilyClient(api_key=self.api_key)
        
    async def search_tavily(self, query: str) -> Dict[str, Any]:
        async with SEARCH_SEMAPHORE:
            return await asyncio.to_thread(self.tavily_client.search, query)


# Model setup with resilient error handling
openai_llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0.7,
    max_tokens=1024,
    streaming=False
)

# Graph nodes with improved error handling and resilience
async def start_operation(state: GraphOneState) -> GraphOneState:
    """Initialize the workflow"""
    if "status" not in state:
        state["status"] = []
    if "errors" not in state:
        state["errors"] = []
    if "llm_successes" not in state:
        state["llm_successes"] = []
    
    state["status"].append({"1": "Workflow started, ready to delegate tasks"})
    return state

async def llm_delegator_node(state: GraphOneState) -> GraphOneState:
    """Run all LLM operations in parallel with resilient error handling"""
    results = {}
    errors = []
    successes = []

    async def resilient_llm_call(fn, key, max_retries=3):
        """Resilient LLM call with exponential backoff"""
        for attempt in range(max_retries):
            try:
                async with RATE_LIMIT_SEMAPHORE:
                    result = await fn(state)
                    results[key] = result.get(key, "")
                    successes.append(key)
                    logger.info(f"✅ {key} succeeded on attempt {attempt + 1}")
                    return
            except Exception as e:
                wait_time = (2 ** attempt) + 1
                logger.warning(f"❌ {key} failed attempt {attempt + 1}: {str(e)}")
                
                # Check for quota exceeded
                if "quota" in str(e).lower() or "rate_limit" in str(e).lower():
                    logger.error(f"🚫 {key} quota/rate limit exceeded, skipping further attempts")
                    break
                    
                if attempt < max_retries - 1:
                    logger.info(f"⏳ Retrying {key} in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"🔥 {key} failed after {max_retries} attempts")
        
        # Record error but don't fail the entire workflow
        errors.append({"node": key, "error": str(e) if 'e' in locals() else "Max retries exceeded"})

    # Run LLM operations in parallel with resilience
    tasks = [
        resilient_llm_call(run_openai_operation, "gpt_response"),
        resilient_llm_call(run_gemini_operation, "gemini_response"),
        resilient_llm_call(run_gemma_operation, "gemma_response"),
    ]
    
    await asyncio.gather(*tasks, return_exceptions=True)

    # Update state with successful results
    for key, result in results.items():
        state[key] = result

    state["llm_successes"] = successes
    
    if errors:
        state["errors"].extend(errors)
    
    success_count = len(successes)
    total_llms = 3
    
    state["status"].append({
        "2": f"LLM delegation completed. Success: {success_count}/{total_llms}, Errors: {len(errors)}"
    })
    
    # Continue workflow even if some LLMs failed, as long as we have at least one success
    if success_count == 0:
        logger.warning("⚠️ All LLMs failed, but continuing with search operations...")
    else:
        logger.info(f"✅ {success_count} LLMs succeeded: {successes}")
    logger.info(f" The state as is at llm_delegator_node: \n {state}")
    return state

async def search_delegator_node(state: GraphOneState) -> GraphOneState:
    """Run all search operations in parallel with error handling"""
    results = {}
    errors = []

    async def safe_search_call(fn, key):
        try:
            async with RATE_LIMIT_SEMAPHORE:
                result = await fn(state)
                results[key] = result.get(key, [])
                logger.info(f"✅ {key} completed successfully")
        except Exception as e:
            logger.error(f"❌ {key} failed: {str(e)}")
            errors.append({"node": key, "error": str(e)})

    # Run search operations in parallel
    tasks = [
        safe_search_call(search_serp_operation, "serp_api_results"),
        safe_search_call(search_tavily_operation, "tavily_results"),
        safe_search_call(llama_index_operation, "llama_index_results"),
    ]
    
    await asyncio.gather(*tasks, return_exceptions=True)

    # Update state with successful results
    for key, result in results.items():
        state[key] = result

    if errors:
        state["errors"].extend(errors)
    
    state["status"].append({
        "3": f"Search delegation completed. Success: {len(results)}, Errors: {len(errors)}"
    })
    logger.info(f" The state as is at search_delegator_node: \n {state}")
    return state

async def run_openai_operation(state: GraphOneState) -> Dict[str, str]:
    """Run OpenAI operation with specific error handling"""
    try:
        async with OPENAI_SEMAPHORE:
            await asyncio.sleep(1)  # Rate limiting delay
            response = await asyncio.to_thread(openai_llm.invoke, state["input"])
            logger.info(f" The state/response as is at run_openai_operation: \n {response}")
            return {"gpt_response": response.content}
    except Exception as e:
        # Let the resilient handler deal with retries
        logger.error(f"OpenAI operation failed: {e}")
        raise

async def run_gemini_operation(state: GraphOneState) -> Dict[str, str]:
    """Run Gemini operation using our resilient async client"""
    try:
        response = await gemini_client.generate_content(state["input"])
        logger.info(f" The state/response as is at run_gemini_operation: \n {response}")
        return {"gemini_response": response}
    except Exception as e:
        logger.error(f"Gemini operation failed: {e}")
        raise

async def run_gemma_operation(state: GraphOneState) -> Dict[str, str]:
    """Run Gemma operation"""
    try:
        response = await run_gemma(state["input"])
        logger.info(f" The state/response as is at run_gemma_operation: \n {response}")
        return {"gemma_response": response}
    except Exception as e:
        logger.error(f"Gemma operation failed: {e}")
        raise

async def search_serp_operation(state: GraphOneState) -> Dict[str, Any]:
    """Run SERP API search"""
    try:
        searcher = SerpApiSearch()
        results = await searcher.search_query(state["input"])
        logger.info(f" The state/response as is at search_serp_operation: \n {results}")
        return {"serp_api_results": results}
    except Exception as e:
        logger.error(f"SERP search failed: {e}")
        raise

async def search_tavily_operation(state: GraphOneState) -> Dict[str, Any]:
    """Run Tavily search"""
    try:
        searcher = TavilyApiSearch()
        results = await searcher.search_tavily(state["input"])
        logger.info(f" The state/response as is at search_tavilty_operation: \n {results}")
        return {"tavily_results": results}
    except Exception as e:
        logger.error(f"Tavily search failed: {e}")
        raise

async def llama_index_operation(state: GraphOneState) -> Dict[str, Any]:
    """Run LlamaIndex RAG operation"""
    try:
        if query_engine is None:
            raise Exception("LlamaIndex not initialized")
        
        question = state["input"]
        response = await asyncio.to_thread(query_engine.query, question)
        logger.info(f" The state/response as is at llama_index_operation: \n {response}")
        return {"llama_index_results": str(response)}
    except Exception as e:
        logger.error(f"LlamaIndex operation failed: {e}")
        raise
    
async def chromadb_operation(state: GraphOneState)-> Dict:
    """Saves the received data into chromadb collection for future use by application
       and it's large language models
    Args:
        state (GraphOneState): it picks up the health data from the state as received
        on the node in the graph and specifically accesses the state attributes, state['attribute'], 
        relevant for the health data to be processed

    Returns:
        Dict: returns a Dict of chromadb saving status for this operation and other metadata
    """
    
    

async def scrapy_operation(state: GraphOneState) -> Dict:
    """Run scrapy spider to crawl the internet for health data related to mental wellbeing and return results then clean it before
    0fj89storing in chromadb as vectorised with embeddings using the cromadb_operation123"""

async def aggregate_llm_responses_operation(state: GraphOneState) -> GraphOneState:
    """Aggregate and analyze LLM responses - resilient to partial failures"""
    try:
        gpt_resp = state.get("gpt_response", "")
        gemini_resp = state.get("gemini_response", "")
        gemma_resp = state.get("gemma_response", "")
        
        # Filter out empty responses
        responses = {
            "gpt": gpt_resp,
            "gemini": gemini_resp,
            "gemma": gemma_resp
        }
        valid_responses = {k: v for k, v in responses.items() if v.strip()}
        
        # Get successful LLMs from previous step
        successful_llms = state.get("llm_successes", [])
        logger.info(f"Aggregating responses from successful LLMs: {successful_llms}")
        
        if len(valid_responses) == 0:
            state["aggregate_results"] = [{
                "message": "No valid LLM responses available for aggregation",
                "successful_llms": successful_llms,
                "search_available": bool(state.get("serp_api_results") or state.get("tavily_results"))
            }]
            return state
        
        if len(valid_responses) == 1:
            # Single response available
            model, response = next(iter(valid_responses.items()))
            state["aggregate_results"] = [{
                "winner": model,
                "response": response,
                "message": f"Single response from {model} (others failed)",
                "successful_llms": successful_llms,
                "method": "single_response"
            }]
            state["status"].append({"4": f"Single response aggregation from {model}"})
            return state
        
        # Multiple responses - do comparison
        embeddings = {}
        for model, response in valid_responses.items():
            try:
                embedding = await embedder.embed_query_async(response)
                embeddings[model] = embedding.reshape(1, -1)
            except Exception as e:
                logger.error(f"Failed to get spaCy embedding for {model}: {e}")
        
        if len(embeddings) < 2:
            # Fallback to first available response
            model, response = next(iter(valid_responses.items()))
            state["aggregate_results"] = [{
                "winner": model,
                "response": response,
                "message": "Embedding comparison failed, using first available response",
                "successful_llms": successful_llms
            }]
            return state
        
        # Calculate similarities using cosine similarity
        similarities = {}
        scores = {model: 0 for model in embeddings.keys()}
        
        models = list(embeddings.keys())
        for i in range(len(models)):
            for j in range(i + 1, len(models)):
                model1, model2 = models[i], models[j]
                sim = float(cosine_similarity(embeddings[model1], embeddings[model2])[0][0])
                similarities[f"{model1}_{model2}"] = sim
                scores[model1] += sim
                scores[model2] += sim
        
        # Determine winner based on similarity scores
        winner = max(scores, key=scores.get)
        winner_response = valid_responses[winner]
        
        result = {
            "winner": winner,
            "response": winner_response,
            "similarities": similarities,
            "agreement_scores": scores,
            "available_models": list(valid_responses.keys()),
            "successful_llms": successful_llms,
            "embedding_method": "spacy_local"
        }
        
        if "aggregate_results" not in state:
            state["aggregate_results"] = []
        state["aggregate_results"].append(result)
        
        state["status"].append({"4": f"Response aggregation completed using {len(valid_responses)} responses"})
        
    except Exception as e:
        logger.error(f"Aggregation failed: {e}")
        state["errors"].append({"node": "aggregate", "error": str(e)})
    logger.info(f" The state as is at aggregate_llm_response_operation: \n {state}")
    return state

async def end_operation(state: GraphOneState) -> GraphOneState:
    """Finalize the workflow"""
    successful_llms = len(state.get("llm_successes", []))
    total_errors = len(state.get("errors", []))
    
    state["status"].append({
        "5": f"Workflow completed - LLM Success: {successful_llms}/3, Total Errors: {total_errors}"
    })
    
    logger.info(f"🏁 Workflow completed with {successful_llms} successful LLMs and {total_errors} errors")
    
    logger.info(f" The state as is at end_operation: \n {state}")
    return state

# Create the graph
def create_graph():
    graph = StateGraph(GraphOneState)
    
    # Add nodes
    graph.add_node("start", start_operation)
    graph.add_node("llm_delegator", llm_delegator_node)
    graph.add_node("search_delegator", search_delegator_node)
    graph.add_node("aggregate", aggregate_llm_responses_operation)
    graph.add_node("end", end_operation)
    
    # Add edges
    graph.add_edge(START, "start")
    graph.add_edge("start", "llm_delegator")
    graph.add_edge("llm_delegator", "search_delegator")
    graph.add_edge("search_delegator", "aggregate")
    graph.add_edge("aggregate", "end")
    graph.add_edge("end", END)
    
    return graph.compile()


async def prompt_graph(user_question):
    """
    Main execution function with resilient error handling.
    Returns only the winner response.
    """
    app = create_graph()
    initial_state = {
        "input": user_question,
        "gpt_response": "",
        "gemma_response": "",
        "gemini_response": "",
        "serp_api_results": [],
        "tavily_results": [],
        "llama_index_results": "",
        "status": [],
        "aggregate_results": [],
        "errors": [],
        "llm_successes": []
    }

    try:
        logger.info("🚀 Starting resilient workflow with error recovery")
        result = await app.ainvoke(initial_state)

        agg_results = result.get("aggregate_results", [])
        if agg_results:
            winner_info = agg_results[0]
            winner_response = winner_info.get("response", "No valid response found.")
            winner_model = winner_info.get("winner", "Unknown")
            logger.info(f"✅ Winner: {winner_model}")
            logger.info(f"💬 Response: {winner_response[:200]}...")
            return {
                "answer": winner_response,
                "model": winner_model,
                "status": result.get("status", []),
                "errors": result.get("errors", [])
            }

        logger.warning("❌ No aggregate result found.")
        return {
            "answer": "Sorry, I couldn’t generate a response.",
            "model": None,
            "status": result.get("status", []),
            "errors": result.get("errors", [])
        }

    except Exception as e:
        logger.error(f"Workflow execution failed: {e}")
        return {
            "answer": "An error occurred during processing.",
            "model": None,
            "status": [],
            "errors": [{"workflow": str(e)}]
        }
