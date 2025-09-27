import spacy
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
import warnings
warnings.filterwarnings('ignore')
from typing import List, Dict, Optional, Tuple, Any
import concurrent.futures
import asyncio
import threading
from dataclasses import dataclass, asdict
import time
import json
from datetime import datetime

@dataclass
class MatchResult:
    """Data class to store matching results"""
    rank: int
    text: str
    original_data: Dict
    similarity: float
    distance: float
    match_type: str  # 'topic' or 'content'
    model_type: str  # 'spacy' or 'sbert'
    processing_time: float

@dataclass
class SystemResult:
    """Data class to store system-level results"""
    system_name: str
    model_type: str
    best_answer: Dict
    combined_score: float
    topic_score: float
    content_score: float
    processing_time: float
    user_input: str
    metadata: Dict

@dataclass
class FinalResult:
    """Data class for the ultimate comparison result"""
    winning_system: str
    winning_answer: Dict
    winning_score: float
    spacy_result: SystemResult
    sbert_result: SystemResult
    comparison_metadata: Dict
    total_processing_time: float

class SpaCyKNNMatcher:
    def __init__(self, dataset, model_name="en_core_web_lg", metric='cosine', n_jobs=-1):
        self.dataset = dataset
        self.metric = metric
        
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            raise Exception(f"Error loading the spacy model {model_name}, confirm it is downloaded")
        
        self.dataset_embeddings = self._generate_embeddings(dataset)
        
        self.knn = NearestNeighbors(
            n_neighbors=min(len(dataset), 10),
            metric=metric,
            n_jobs=n_jobs
        )
        
        self.knn.fit(self.dataset_embeddings)
    
    def _generate_embeddings(self, texts):
        embeddings = []
        for text in texts:
            doc = self.nlp(text)
            if doc.has_vector:
                embeddings.append(doc.vector)
            else:
                embeddings.append(np.zeros(self.nlp.vocab.vectors_length))
        
        return np.array(embeddings)
    
    def find_similar(self, query, k=5, return_distances=True):
        start_time = time.time()
        query_embedding = self._generate_embeddings([query])
        k = min(k, len(self.dataset))
        
        distances, indices = self.knn.kneighbors(query_embedding, n_neighbors=k)
        processing_time = time.time() - start_time
        
        results = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            item = {
                'rank': i + 1,
                'text': self.dataset[idx],
                'index': idx,
                'processing_time': processing_time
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

class SBERTKNNMatcher:
    def __init__(self, dataset, model_name="all-MiniLM-L6-v2", metric='cosine', n_jobs=-1):
        """
        Initialize SBERT KNN matcher
        
        Args:
            dataset: Array of strings to search through
            model_name: SBERT model name (default: all-MiniLM-L6-v2)
            metric: Distance metric
            n_jobs: Number of parallel jobs
        """
        self.dataset = dataset
        self.metric = metric
        self.model_name = model_name
        
        print(f"Loading SBERT model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        
        print("Generating SBERT embeddings...")
        self.dataset_embeddings = self._generate_embeddings(dataset)
        
        self.knn = NearestNeighbors(
            n_neighbors=min(len(dataset), 10),
            metric=metric,
            n_jobs=n_jobs
        )
        
        self.knn.fit(self.dataset_embeddings)
    
    def _generate_embeddings(self, texts):
        """Generate SBERT embeddings for texts"""
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings
    
    def find_similar(self, query, k=5, return_distances=True):
        start_time = time.time()
        query_embedding = self._generate_embeddings([query])
        k = min(k, len(self.dataset))
        
        distances, indices = self.knn.kneighbors(query_embedding, n_neighbors=k)
        processing_time = time.time() - start_time
        
        results = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            item = {
                'rank': i + 1,
                'text': self.dataset[idx],
                'index': idx,
                'processing_time': processing_time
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

class BaseHealthQASystem:
    """Base class for health QA systems"""
    
    def __init__(self, health_dataset: List[Dict], system_name: str):
        self.health_dataset = health_dataset
        self.system_name = system_name
        self.topics = [item.get('topic', item.get('question', '')) for item in health_dataset]
        self.contents = [item.get('content', '') for item in health_dataset]
    
    def match_topics(self, user_input: str, k: int = 3) -> List[MatchResult]:
        """Match user input against topics - to be implemented by subclasses"""
        raise NotImplementedError
    
    def match_contents(self, user_input: str, k: int = 3) -> List[MatchResult]:
        """Match user input against contents - to be implemented by subclasses"""
        raise NotImplementedError
    
    def parallel_matching(self, user_input: str, k: int = 3) -> Tuple[List[MatchResult], List[MatchResult]]:
        """Run topic and content matching in parallel"""
        print(f"\n🚀 [{self.system_name}] STARTING PARALLEL MATCHING")
        print("=" * 60)
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            topic_future = executor.submit(self.match_topics, user_input, k)
            content_future = executor.submit(self.match_contents, user_input, k)
            
            topic_results = topic_future.result()
            content_results = content_future.result()
        
        return topic_results, content_results
    
    def validate_and_select_best_answer(self, 
                                       topic_results: List[MatchResult], 
                                       content_results: List[MatchResult],
                                       user_input: str) -> Dict:
        """Validate both results and return the best answer"""
        print(f"\n🎯 [{self.system_name}] VALIDATION AND BEST ANSWER SELECTION")
        print("=" * 60)
        
        answer_scores = {}
        
        # Score based on topic matches
        for result in topic_results:
            data_index = self.health_dataset.index(result.original_data)
            if data_index not in answer_scores:
                answer_scores[data_index] = {'topic_score': 0, 'content_score': 0, 'data': result.original_data}
            
            topic_score = result.similarity * (1 / result.rank)
            answer_scores[data_index]['topic_score'] = max(answer_scores[data_index]['topic_score'], topic_score)
        
        # Score based on content matches
        for result in content_results:
            data_index = self.health_dataset.index(result.original_data)
            if data_index not in answer_scores:
                answer_scores[data_index] = {'topic_score': 0, 'content_score': 0, 'data': result.original_data}
            
            content_score = result.similarity * (1 / result.rank)
            answer_scores[data_index]['content_score'] = max(answer_scores[data_index]['content_score'], content_score)
        
        # Calculate combined scores
        for index in answer_scores:
            topic_weight = 0.4
            content_weight = 0.6
            
            combined_score = (topic_weight * answer_scores[index]['topic_score'] + 
                            content_weight * answer_scores[index]['content_score'])
            answer_scores[index]['combined_score'] = combined_score
        
        if not answer_scores:
            return {
                'status': 'no_match',
                'message': 'No suitable matches found',
                'user_input': user_input
            }
        
        best_index = max(answer_scores.keys(), key=lambda x: answer_scores[x]['combined_score'])
        best_answer = answer_scores[best_index]
        
        # Print validation results
        print(f"📊 [{self.system_name}] SCORING RESULTS:")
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

class SpaCyHealthQASystem(BaseHealthQASystem):
    def __init__(self, health_dataset: List[Dict], model_name="en_core_web_lg"):
        super().__init__(health_dataset, "SpaCy-KNN")
        self.model_name = model_name
        
        print(f"[SpaCy] Initializing topic matcher...")
        self.topic_matcher = SpaCyKNNMatcher(self.topics, model_name=model_name)
        
        print(f"[SpaCy] Initializing content matcher...")
        self.content_matcher = SpaCyKNNMatcher(self.contents, model_name=model_name)
        
        print(f"[SpaCy] Health QA System initialized successfully!")
    
    def match_topics(self, user_input: str, k: int = 3) -> List[MatchResult]:
        print(f"\n🔍 [SpaCy] TOPIC MATCHING for: '{user_input}'")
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
                match_type='topic',
                model_type='spacy',
                processing_time=result['processing_time']
            )
            match_results.append(match_result)
            
            print(f"  {result['rank']}. Topic: '{result['text']}'")
            print(f"     Similarity: {result['similarity']:.4f}")
        
        return match_results
    
    def match_contents(self, user_input: str, k: int = 3) -> List[MatchResult]:
        print(f"\n🔍 [SpaCy] CONTENT MATCHING for: '{user_input}'")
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
                match_type='content',
                model_type='spacy',
                processing_time=result['processing_time']
            )
            match_results.append(match_result)
            
            print(f"  {result['rank']}. Content: '{match_result.text}'")
            print(f"     Topic: '{self.health_dataset[result['index']].get('topic', 'N/A')}'")
            print(f"     Similarity: {result['similarity']:.4f}")
        
        return match_results

class SBERTHealthQASystem(BaseHealthQASystem):
    def __init__(self, health_dataset: List[Dict], model_name="all-MiniLM-L6-v2"):
        super().__init__(health_dataset, "SBERT-KNN")
        self.model_name = model_name
        
        print(f"[SBERT] Initializing topic matcher...")
        self.topic_matcher = SBERTKNNMatcher(self.topics, model_name=model_name)
        
        print(f"[SBERT] Initializing content matcher...")
        self.content_matcher = SBERTKNNMatcher(self.contents, model_name=model_name)
        
        print(f"[SBERT] Health QA System initialized successfully!")
    
    def match_topics(self, user_input: str, k: int = 3) -> List[MatchResult]:
        print(f"\n🔍 [SBERT] TOPIC MATCHING for: '{user_input}'")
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
                match_type='topic',
                model_type='sbert',
                processing_time=result['processing_time']
            )
            match_results.append(match_result)
            
            print(f"  {result['rank']}. Topic: '{result['text']}'")
            print(f"     Similarity: {result['similarity']:.4f}")
        
        return match_results
    
    def match_contents(self, user_input: str, k: int = 3) -> List[MatchResult]:
        print(f"\n🔍 [SBERT] CONTENT MATCHING for: '{user_input}'")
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
                match_type='content',
                model_type='sbert',
                processing_time=result['processing_time']
            )
            match_results.append(match_result)
            
            print(f"  {result['rank']}. Content: '{match_result.text}'")
            print(f"     Topic: '{self.health_dataset[result['index']].get('topic', 'N/A')}'")
            print(f"     Similarity: {result['similarity']:.4f}")
        
        return match_results

async def knn_spacy_health_qa(dataset: List[Dict], user_input: str, k: int = 3) -> SystemResult:
    """Async SpaCy-based health QA function"""
    start_time = time.time()
    
    # Run in thread pool to avoid blocking
    loop = asyncio.get_event_loop()
    
    def run_spacy_qa():
        qa_system = SpaCyHealthQASystem(dataset)
        topic_results, content_results = qa_system.parallel_matching(user_input, k)
        result = qa_system.validate_and_select_best_answer(topic_results, content_results, user_input)
        return qa_system, result
    
    qa_system, result = await loop.run_in_executor(None, run_spacy_qa)
    
    processing_time = time.time() - start_time
    
    if result['status'] == 'success':
        print(f"\n🎉 [SpaCy] FINAL ANSWER")
        print("=" * 60)
        print(f"📋 Topic: {result['best_answer'].get('topic', 'N/A')}")
        print(f"💡 Answer: {result['best_answer'].get('content', 'N/A')}")
        print(f"⚡ Processing Time: {processing_time:.3f} seconds")
        print(f"🎯 Confidence Score: {result['combined_score']:.4f}")
        
        metadata = {
            'model_name': qa_system.model_name,
            'embedding_dimensions': qa_system.topic_matcher.nlp.vocab.vectors_length,
            'dataset_size': len(dataset),
            'k_neighbors': k,
            'timestamp': datetime.now().isoformat()
        }
        
        return SystemResult(
            system_name="SpaCy-KNN",
            model_type="spacy",
            best_answer=result['best_answer'],
            combined_score=result['combined_score'],
            topic_score=result['topic_score'],
            content_score=result['content_score'],
            processing_time=processing_time,
            user_input=user_input,
            metadata=metadata
        )
    else:
        return SystemResult(
            system_name="SpaCy-KNN",
            model_type="spacy",
            best_answer={},
            combined_score=0.0,
            topic_score=0.0,
            content_score=0.0,
            processing_time=processing_time,
            user_input=user_input,
            metadata={'error': 'No match found'}
        )

async def knn_sbert_health_qa(dataset: List[Dict], user_input: str, k: int = 3) -> SystemResult:
    """Async SBERT-based health QA function"""
    start_time = time.time()
    
    loop = asyncio.get_event_loop()
    
    def run_sbert_qa():
        qa_system = SBERTHealthQASystem(dataset)
        topic_results, content_results = qa_system.parallel_matching(user_input, k)
        result = qa_system.validate_and_select_best_answer(topic_results, content_results, user_input)
        return qa_system, result
    
    qa_system, result = await loop.run_in_executor(None, run_sbert_qa)
    
    processing_time = time.time() - start_time
    
    if result['status'] == 'success':
        print(f"\n🎉 [SBERT] FINAL ANSWER")
        print("=" * 60)
        print(f"📋 Topic: {result['best_answer'].get('topic', 'N/A')}")
        print(f"💡 Answer: {result['best_answer'].get('content', 'N/A')}")
        print(f"⚡ Processing Time: {processing_time:.3f} seconds")
        print(f"🎯 Confidence Score: {result['combined_score']:.4f}")
        
        metadata = {
            'model_name': qa_system.model_name,
            'embedding_dimensions': qa_system.topic_matcher.model.get_sentence_embedding_dimension(),
            'dataset_size': len(dataset),
            'k_neighbors': k,
            'timestamp': datetime.now().isoformat()
        }
        
        return SystemResult(
            system_name="SBERT-KNN",
            model_type="sbert",
            best_answer=result['best_answer'],
            combined_score=result['combined_score'],
            topic_score=result['topic_score'],
            content_score=result['content_score'],
            processing_time=processing_time,
            user_input=user_input,
            metadata=metadata
        )
    else:
        return SystemResult(
            system_name="SBERT-KNN",
            model_type="sbert",
            best_answer={},
            combined_score=0.0,
            topic_score=0.0,
            content_score=0.0,
            processing_time=processing_time,
            user_input=user_input,
            metadata={'error': 'No match found'}
        )

async def ultimate_health_qa_system(dataset: List[Dict], user_input: str, k: int = 3) -> FinalResult:
    """
    Ultimate async health QA system that runs both SpaCy and SBERT in parallel
    and determines the overall best answer
    """
    print(f"\n🌟 ULTIMATE HEALTH QA SYSTEM")
    print("=" * 80)
    print(f"🔍 Query: '{user_input}'")
    print(f"🏥 Dataset Size: {len(dataset)} health topics")
    print(f"🎯 K-Neighbors: {k}")
    print("=" * 80)
    
    start_time = time.time()
    
    # Run both systems asynchronously in parallel
    spacy_task = asyncio.create_task(knn_spacy_health_qa(dataset, user_input, k))
    sbert_task = asyncio.create_task(knn_sbert_health_qa(dataset, user_input, k))
    
    # Wait for both to complete
    spacy_result, sbert_result = await asyncio.gather(spacy_task, sbert_task)
    
    total_processing_time = time.time() - start_time
    
    # Determine the ultimate winner
    print(f"\n🏆 ULTIMATE COMPARISON")
    print("=" * 80)
    
    print(f"📊 SpaCy System:")
    print(f"   Combined Score: {spacy_result.combined_score:.4f}")
    print(f"   Topic Score: {spacy_result.topic_score:.4f}")
    print(f"   Content Score: {spacy_result.content_score:.4f}")
    print(f"   Processing Time: {spacy_result.processing_time:.3f}s")
    
    print(f"\n📊 SBERT System:")
    print(f"   Combined Score: {sbert_result.combined_score:.4f}")
    print(f"   Topic Score: {sbert_result.topic_score:.4f}")
    print(f"   Content Score: {sbert_result.content_score:.4f}")
    print(f"   Processing Time: {sbert_result.processing_time:.3f}s")
    
    # Determine winner based on combined score
    if spacy_result.combined_score > sbert_result.combined_score:
        winner = "SpaCy-KNN"
        winning_answer = spacy_result.best_answer
        winning_score = spacy_result.combined_score
        score_difference = spacy_result.combined_score - sbert_result.combined_score
    else:
        winner = "SBERT-KNN"
        winning_answer = sbert_result.best_answer
        winning_score = sbert_result.combined_score
        score_difference = sbert_result.combined_score - spacy_result.combined_score
    
    comparison_metadata = {
        'score_difference': score_difference,
        'spacy_faster': spacy_result.processing_time < sbert_result.processing_time,
        'speed_difference': abs(spacy_result.processing_time - sbert_result.processing_time),
        'both_found_same_answer': (
            spacy_result.best_answer.get('topic', '') == sbert_result.best_answer.get('topic', '')
            if spacy_result.best_answer and sbert_result.best_answer else False
        ),
        'comparison_timestamp': datetime.now().isoformat(),
        'total_systems_compared': 2
    }
    
    print(f"\n🥇 WINNER: {winner}")
    print(f"📈 Winning Score: {winning_score:.4f}")
    print(f"📊 Score Difference: {score_difference:.4f}")
    print(f"⚡ Total Processing Time: {total_processing_time:.3f}s")
    
    if comparison_metadata['both_found_same_answer']:
        print("✅ Both systems found the SAME answer!")
    else:
        print("🔄 Systems found DIFFERENT answers")
    
    print(f"\n🎯 ULTIMATE BEST ANSWER:")
    print("=" * 60)
    print(f"📋 Topic: {winning_answer.get('topic', 'N/A')}")
    print(f"💡 Answer: {winning_answer.get('content', 'N/A')}")
    print(f"🏆 Winner: {winner}")
    print(f"🎯 Confidence: {winning_score:.4f}")
    
    return FinalResult(
        winning_system=winner,
        winning_answer=winning_answer,
        winning_score=winning_score,
        spacy_result=spacy_result,
        sbert_result=sbert_result,
        comparison_metadata=comparison_metadata,
        total_processing_time=total_processing_time
    )

def export_results_to_json(final_result: FinalResult, filename: Optional[str] = None):
    """Export comprehensive results to JSON for research analysis"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"health_qa_results_{timestamp}.json"
    
    # Convert dataclasses to dictionaries
    result_dict = {
        'final_result': asdict(final_result),
        'export_metadata': {
            'export_timestamp': datetime.now().isoformat(),
            'filename': filename,
            'version': '2.0',
            'systems_compared': ['SpaCy-KNN', 'SBERT-KNN']
        }
    }
    
    with open(filename, 'w') as f:
        json.dump(result_dict, f, indent=2, default=str)
    
    print(f"\n💾 Results exported to: {filename}")
    return filename

if __name__ == "__main__":
    health_dataset = [
        {
            "topic": "Common cold symptoms",
            "content": "Common cold symptoms include a runny nose, sore throat, sneezing, and coughing. These symptoms usually appear one to three days after exposure to the virus."
        },
        {
            "topic": "Relieving stress",
            "content": "To relieve stress, try deep breathing exercises, mindfulness meditation, regular physical activity, or spending time on a hobby you enjoy. Getting enough sleep and maintaining a balanced diet can also help."
        },
        {
            "topic": "Water intake",
            "content": "The general recommendation is to drink about eight 8-ounce glasses of water per day, which is roughly 2 liters. However, individual needs can vary based on factors like activity level, climate, and overall health."
        },
        {
            "topic": "Regular exercise",
            "content": "Regular exercise can help improve cardiovascular health, strengthen muscles and bones, manage weight, boost mood, and increase energy levels."
        },
        {
            "topic": "Healthy breakfast",
            "content": "Healthy breakfast options include oatmeal with fruit, scrambled eggs with whole-wheat toast, a Greek yogurt parfait, or a smoothie made with spinach, fruit, and protein powder."
        },
        {
            "topic": "Balanced diet",
            "content": "A balanced diet includes a variety of foods from all food groups: fruits, vegetables, grains, protein foods, and dairy. It provides your body with the necessary nutrients to function correctly."
        },
        {
            "topic": "Heart attack",
            "content": "Warning signs of a heart attack can include chest pain or discomfort, shortness of breath, pain in the arms, back, neck, or jaw, and feeling lightheaded or nauseous. If you experience these symptoms, seek immediate medical help."
        },
        {
            "question": "Sleep quality",
            "content": "To improve sleep quality, establish a consistent sleep schedule, create a relaxing bedtime routine, make sure your bedroom is dark and cool, and avoid caffeine and large meals before bed."
        },
        {
            "topic": "Mental health",
            "content": "Mental health is crucial for overall well-being. It affects how we think, feel, and act, and it's essential for managing stress, building relationships, and making healthy choices."
        },
        {
            "topic": "Headaches",
            "content": "Natural headache remedies can include drinking plenty of water, applying a cold compress to your forehead, massaging your neck and temples, or practicing relaxation techniques. Consult a doctor for persistent or severe headaches."
        }
    ]

    async def main():
        test_questions = [
            "Help me relieve stress and anxiety",
            "What should I eat for breakfast?",
            "I'm having trouble sleeping at night",
            "How much water should I drink daily?",
            "What are the signs of a heart attack?"
        ]

        print("🏥 ULTIMATE HEALTH QA SYSTEM - SPACY vs SBERT COMPARISON")
        print("=" * 80)

        all_results = []

        for i, question in enumerate(test_questions):
            print(f"\n\n🔸 TEST {i+1}/5")
            print("=" * 80)
            
            final_result = await ultimate_health_qa_system(health_dataset, question, k=3)
            all_results.append(final_result)
            
            # Export individual result
            export_results_to_json(final_result, f"test_{i+1}_results.json")
            
            if i < len(test_questions) - 1:
                print("\n" + "⏳ Moving to next question..." + "\n")
                await asyncio.sleep(1)  # Brief pause between questions

        # Generate comprehensive comparison report
        print(f"\n\n📊 COMPREHENSIVE COMPARISON REPORT")
        print("=" * 80)
        
        spacy_wins = sum(1 for result in all_results if result.winning_system == "SpaCy-KNN")
        sbert_wins = sum(1 for result in all_results if result.winning_system == "SBERT-KNN")
        
        avg_spacy_score = np.mean([result.spacy_result.combined_score for result in all_results])
        avg_sbert_score = np.mean([result.sbert_result.combined_score for result in all_results])
        
        avg_spacy_time = np.mean([result.spacy_result.processing_time for result in all_results])
        avg_sbert_time = np.mean([result.sbert_result.processing_time for result in all_results])
        
        total_processing_time = sum([result.total_processing_time for result in all_results])
        
        print(f"🏆 OVERALL WINNER STATISTICS:")
        print(f"   SpaCy-KNN Wins: {spacy_wins}/{len(test_questions)}")
        print(f"   SBERT-KNN Wins: {sbert_wins}/{len(test_questions)}")
        print(f"   Overall Champion: {'SpaCy-KNN' if spacy_wins > sbert_wins else 'SBERT-KNN' if sbert_wins > spacy_wins else 'TIE'}")
        
        print(f"\n📈 AVERAGE PERFORMANCE METRICS:")
        print(f"   SpaCy Average Score: {avg_spacy_score:.4f}")
        print(f"   SBERT Average Score: {avg_sbert_score:.4f}")
        print(f"   Score Advantage: {abs(avg_spacy_score - avg_sbert_score):.4f} ({'SpaCy' if avg_spacy_score > avg_sbert_score else 'SBERT'})")
        
        print(f"\n⚡ SPEED COMPARISON:")
        print(f"   SpaCy Average Time: {avg_spacy_time:.3f}s")
        print(f"   SBERT Average Time: {avg_sbert_time:.3f}s")
        print(f"   Speed Advantage: {abs(avg_spacy_time - avg_sbert_time):.3f}s ({'SpaCy' if avg_spacy_time < avg_sbert_time else 'SBERT'})")
        print(f"   Total Processing Time: {total_processing_time:.3f}s")
        
        # Agreement analysis
        same_answers = sum(1 for result in all_results if result.comparison_metadata['both_found_same_answer'])
        agreement_rate = same_answers / len(test_questions) * 100
        
        print(f"\n🤝 SYSTEM AGREEMENT ANALYSIS:")
        print(f"   Questions with Same Answer: {same_answers}/{len(test_questions)}")
        print(f"   Agreement Rate: {agreement_rate:.1f}%")
        
        # Export comprehensive results
        comprehensive_result = {
            'summary_statistics': {
                'total_questions': len(test_questions),
                'spacy_wins': spacy_wins,
                'sbert_wins': sbert_wins,
                'overall_champion': 'SpaCy-KNN' if spacy_wins > sbert_wins else 'SBERT-KNN' if sbert_wins > spacy_wins else 'TIE',
                'avg_spacy_score': avg_spacy_score,
                'avg_sbert_score': avg_sbert_score,
                'avg_spacy_time': avg_spacy_time,
                'avg_sbert_time': avg_sbert_time,
                'total_processing_time': total_processing_time,
                'agreement_rate': agreement_rate
            },
            'individual_results': [asdict(result) for result in all_results],
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'dataset_size': len(health_dataset),
                'k_neighbors': 3,
                'models_used': {
                    'spacy': 'en_core_web_lg',
                    'sbert': 'all-MiniLM-L6-v2'
                }
            }
        }
        
        with open('comprehensive_health_qa_comparison.json', 'w') as f:
            json.dump(comprehensive_result, f, indent=2, default=str)
        
        print(f"\n💾 Comprehensive results saved to: comprehensive_health_qa_comparison.json")
        
        # Display detailed question-by-question breakdown
        print(f"\n📋 DETAILED QUESTION-BY-QUESTION BREAKDOWN:")
        print("=" * 80)
        
        for i, (question, result) in enumerate(zip(test_questions, all_results)):
            print(f"\n🔍 Question {i+1}: '{question}'")
            print(f"   🏆 Winner: {result.winning_system}")
            print(f"   🎯 Winning Score: {result.winning_score:.4f}")
            print(f"   📊 SpaCy Score: {result.spacy_result.combined_score:.4f}")
            print(f"   📊 SBERT Score: {result.sbert_result.combined_score:.4f}")
            print(f"   ⚡ Processing Time: {result.total_processing_time:.3f}s")
            print(f"   🤝 Same Answer: {'Yes' if result.comparison_metadata['both_found_same_answer'] else 'No'}")
            
            winning_topic = result.winning_answer.get('topic', 'N/A')
            print(f"   📋 Best Topic Match: '{winning_topic}'")
        
        print(f"\n✅ ALL TESTS COMPLETED!")
        print(f"🎉 ULTIMATE HEALTH QA SYSTEM ANALYSIS FINISHED!")
        print("=" * 80)
        
        return all_results

    # Run the async main function
    try:
        all_results = asyncio.run(main())
        print("\n🎊 System successfully completed all comparisons!")
    except Exception as e:
        print(f"\n❌ Error during execution: {e}")
        import traceback
        traceback.print_exc()

# Additional utility functions for research and analysis
def analyze_embedding_similarities(spacy_system, sbert_system, query_list):
    """
    Advanced function to analyze embedding similarities between systems
    """
    print(f"\n🔬 EMBEDDING SIMILARITY ANALYSIS")
    print("=" * 60)
    
    for query in query_list:
        print(f"\n📝 Query: '{query}'")
        
        # Get embeddings from both systems
        spacy_query_emb = spacy_system.topic_matcher._generate_embeddings([query])[0]
        sbert_query_emb = sbert_system.topic_matcher._generate_embeddings([query])[0]
        
        # Calculate similarity between the query embeddings
        embedding_similarity = cosine_similarity([spacy_query_emb], [sbert_query_emb])[0][0]
        
        print(f"   🔗 Cross-system embedding similarity: {embedding_similarity:.4f}")
        print(f"   📐 SpaCy embedding shape: {spacy_query_emb.shape}")
        print(f"   📐 SBERT embedding shape: {sbert_query_emb.shape}")

def performance_profiler(func_name, processing_time, system_name):
    """
    Simple performance profiler for system optimization
    """
    if processing_time < 0.5:
        performance_grade = "🟢 EXCELLENT"
    elif processing_time < 1.0:
        performance_grade = "🟡 GOOD"
    elif processing_time < 2.0:
        performance_grade = "🟠 FAIR"
    else:
        performance_grade = "🔴 SLOW"
    
    return {
        'function': func_name,
        'system': system_name,
        'time': processing_time,
        'grade': performance_grade
    }