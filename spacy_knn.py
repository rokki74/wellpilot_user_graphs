import spacy
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics.pairwise import cosine_similarity
import warnings
warnings.filterwarnings('ignore')
from typing import List, Dict, Optional, Tuple
import concurrent.futures
import threading
from dataclasses import dataclass
import time

@dataclass
class MatchResult:
    """Data class to store matching results"""
    rank: int
    text: str
    original_data: Dict
    similarity: float
    distance: float
    match_type: str  # 'topic' or 'content'

class SpaCyKNNMatcher:
    def __init__(self, dataset, model_name="en_core_web_lg", metric='cosine', n_jobs=-1):
        """
        Initialize KNN matcher with spaCy embeddings
        
        Args:
            dataset (list): Array of strings to search through
            model_name (str): SpaCy model name
            metric (str): Distance metric ('cosine', 'euclidean', etc.)
            n_jobs (int): Number of parallel jobs (-1 for all cores)
        """
        self.dataset = dataset
        self.metric = metric
        
        # Load spaCy model
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            raise Exception(f"Error loading the spacy model {model_name}, confirm it is downloaded")
        
        # Generate embeddings for the dataset
        self.dataset_embeddings = self._generate_embeddings(dataset)
        
        # Initialize KNN model
        self.knn = NearestNeighbors(
            n_neighbors=min(len(dataset), 10),
            metric=metric,
            n_jobs=n_jobs
        )
        
        # Fit the model
        self.knn.fit(self.dataset_embeddings)
    
    def _generate_embeddings(self, texts):
        """Generate embeddings for a list of texts"""
        embeddings = []
        for text in texts:
            doc = self.nlp(text)
            if doc.has_vector:
                embeddings.append(doc.vector)
            else:
                embeddings.append(np.zeros(self.nlp.vocab.vectors_length))
        
        return np.array(embeddings)
    
    def find_similar(self, query, k=5, return_distances=True):
        """Find k most similar items to the query"""
        query_embedding = self._generate_embeddings([query])
        k = min(k, len(self.dataset))
        
        distances, indices = self.knn.kneighbors(query_embedding, n_neighbors=k)
        
        results = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            item = {
                'rank': i + 1,
                'text': self.dataset[idx],
                'index': idx
            }
            
            if return_distances:
                if self.metric == 'cosine':
                    similarity = 1 - dist
                else:
                    similarity = 1 / (1 + dist)
                
                item['similarity'] = similarity
                item['distance'] = dist
            
            results.append(item)
        
        return results

class HealthQuestionAnsweringSystem:
    def __init__(self, health_dataset: List[Dict], model_name="en_core_web_lg"):
        """
        Initialize the Health QA System
        
        Args:
            health_dataset: List of dictionaries with 'topic' and 'content' keys
            model_name: SpaCy model to use
        """
        self.health_dataset = health_dataset
        self.model_name = model_name
        
        # Extract topics and contents for separate matching
        self.topics = [item.get('topic', item.get('question', '')) for item in health_dataset]
        self.contents = [item.get('content', '') for item in health_dataset]
        
        # Initialize separate matchers for topics and contents
        print("Initializing topic matcher...")
        self.topic_matcher = SpaCyKNNMatcher(self.topics, model_name=model_name)
        
        print("Initializing content matcher...")
        self.content_matcher = SpaCyKNNMatcher(self.contents, model_name=model_name)
        
        print("Health QA System initialized successfully!")
        print(f"Dataset contains {len(health_dataset)} health topics")
    
    def match_topics(self, user_input: str, k: int = 3) -> List[MatchResult]:
        """Match user input against topics"""
        print(f"\n🔍 TOPIC MATCHING for: '{user_input}'")
        print("-" * 50)
        
        results = self.topic_matcher.find_similar(user_input, k=k)
        match_results = []
        
        for result in results:
            match_result = MatchResult(
                rank=result['rank'],
                text=result['text'],
                original_data=self.health_dataset[result['index']],
                similarity=result['similarity'],
                distance=result['distance'],
                match_type='topic'
            )
            match_results.append(match_result)
            
            print(f"  {result['rank']}. Topic: '{result['text']}'")
            print(f"     Similarity: {result['similarity']:.4f}")
        
        return match_results
    
    def match_contents(self, user_input: str, k: int = 3) -> List[MatchResult]:
        """Match user input against contents"""
        print(f"\n🔍 CONTENT MATCHING for: '{user_input}'")
        print("-" * 50)
        
        results = self.content_matcher.find_similar(user_input, k=k)
        match_results = []
        
        for result in results:
            match_result = MatchResult(
                rank=result['rank'],
                text=result['text'][:100] + "..." if len(result['text']) > 100 else result['text'],
                original_data=self.health_dataset[result['index']],
                similarity=result['similarity'],
                distance=result['distance'],
                match_type='content'
            )
            match_results.append(match_result)
            
            print(f"  {result['rank']}. Content: '{match_result.text}'")
            print(f"     Topic: '{self.health_dataset[result['index']].get('topic', 'N/A')}'")
            print(f"     Similarity: {result['similarity']:.4f}")
        
        return match_results
    
    def parallel_matching(self, user_input: str, k: int = 3) -> Tuple[List[MatchResult], List[MatchResult]]:
        """Run topic and content matching in parallel"""
        print("\n🚀 STARTING PARALLEL MATCHING")
        print("=" * 60)
        
        topic_results = None
        content_results = None
        
        # Use ThreadPoolExecutor for parallel execution
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            # Submit both matching tasks
            topic_future = executor.submit(self.match_topics, user_input, k)
            content_future = executor.submit(self.match_contents, user_input, k)
            
            # Get results as they complete
            topic_results = topic_future.result()
            content_results = content_future.result()
        
        return topic_results, content_results
    
    def validate_and_select_best_answer(self, 
                                       topic_results: List[MatchResult], 
                                       content_results: List[MatchResult],
                                       user_input: str) -> Dict:
        """
        Validate both results and return the best answer
        
        The validator selects the content where both topic and content 
        had the highest combined ranking when matching with user prompt
        """
        print(f"\n🎯 VALIDATION AND BEST ANSWER SELECTION")
        print("=" * 60)
        
        # Create a scoring system that combines topic and content matches
        answer_scores = {}
        
        # Score based on topic matches (higher similarity = better score)
        for result in topic_results:
            data_index = self.health_dataset.index(result.original_data)
            if data_index not in answer_scores:
                answer_scores[data_index] = {'topic_score': 0, 'content_score': 0, 'data': result.original_data}
            
            # Higher similarity and lower rank = higher score
            topic_score = result.similarity * (1 / result.rank)
            answer_scores[data_index]['topic_score'] = max(answer_scores[data_index]['topic_score'], topic_score)
        
        # Score based on content matches
        for result in content_results:
            data_index = self.health_dataset.index(result.original_data)
            if data_index not in answer_scores:
                answer_scores[data_index] = {'topic_score': 0, 'content_score': 0, 'data': result.original_data}
            
            # Higher similarity and lower rank = higher score
            content_score = result.similarity * (1 / result.rank)
            answer_scores[data_index]['content_score'] = max(answer_scores[data_index]['content_score'], content_score)
        
        # Calculate combined scores
        for index in answer_scores:
            topic_weight = 0.4  # Topic matching weight
            content_weight = 0.6  # Content matching weight (slightly higher)
            
            combined_score = (topic_weight * answer_scores[index]['topic_score'] + 
                            content_weight * answer_scores[index]['content_score'])
            answer_scores[index]['combined_score'] = combined_score
        
        # Find the best answer
        if not answer_scores:
            return {
                'status': 'no_match',
                'message': 'No suitable matches found',
                'user_input': user_input
            }
        
        best_index = max(answer_scores.keys(), key=lambda x: answer_scores[x]['combined_score'])
        best_answer = answer_scores[best_index]
        
        # Print validation results
        print(f"📊 SCORING RESULTS:")
        print(f"   Query: '{user_input}'")
        print(f"   Evaluated {len(answer_scores)} potential answers")
        print()
        
        for idx, (index, scores) in enumerate(sorted(answer_scores.items(), 
                                                   key=lambda x: x[1]['combined_score'], 
                                                   reverse=True)[:3]):
            topic = scores['data'].get('topic', scores['data'].get('question', 'N/A'))
            print(f"   {idx+1}. Topic: '{topic}'")
            print(f"      Topic Score: {scores['topic_score']:.4f}")
            print(f"      Content Score: {scores['content_score']:.4f}")
            print(f"      Combined Score: {scores['combined_score']:.4f}")
            if idx == 0:
                print("      ⭐ SELECTED AS BEST ANSWER")
            print()
        
        return {
            'status': 'success',
            'best_answer': best_answer['data'],
            'combined_score': best_answer['combined_score'],
            'topic_score': best_answer['topic_score'],
            'content_score': best_answer['content_score'],
            'user_input': user_input,
            'all_scores': answer_scores
        }
    
    def answer_question(self, user_input: str, k: int = 3) -> Dict:
        """
        Main method to answer a health question
        
        Args:
            user_input: The health question/query
            k: Number of top matches to consider
            
        Returns:
            Dictionary with the best answer and scoring details
        """
        start_time = time.time()
        
        print(f"\n💬 HEALTH QUESTION: '{user_input}'")
        print("=" * 80)
        
        # Step 1: Parallel matching
        topic_results, content_results = self.parallel_matching(user_input, k)
        
        # Step 2: Validation and selection
        best_result = self.validate_and_select_best_answer(topic_results, content_results, user_input)
        
        # Step 3: Display final answer
        processing_time = time.time() - start_time
        
        if best_result['status'] == 'success':
            print(f"\n🎉 FINAL ANSWER")
            print("=" * 60)
            print(f"📋 Topic: {best_result['best_answer'].get('topic', 'N/A')}")
            print(f"💡 Answer: {best_result['best_answer'].get('content', 'N/A')}")
            print(f"⚡ Processing Time: {processing_time:.3f} seconds")
            print(f"🎯 Confidence Score: {best_result['combined_score']:.4f}")
        else:
            print(f"\n❌ No suitable answer found")
            print(f"⚡ Processing Time: {processing_time:.3f} seconds")
        
        return best_result

# Enhanced main function
def knn_spacy_health_qa(dataset: List[Dict], user_input: Optional[str] = None):
    """
    Enhanced health question-answering function using parallel KNN matching
    """
    if user_input is None:
        user_input = "How can I improve my sleep quality?"
    
    # Initialize the QA system
    qa_system = HealthQuestionAnsweringSystem(dataset)
    
    # Get the answer
    result = qa_system.answer_question(user_input, k=3)
    
    return qa_system, result


def spacy_knn_matcher(prompt:str, dataset: List[Dict]):
    qa_system, result = knn_spacy_health_qa(dataset, prompt)
    return{ "qa_system": qa_system, "result": result}