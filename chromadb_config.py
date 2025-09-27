import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from sentence_transformers import SentenceTransformer
import os
from datetime import datetime, timezone
from typing import List, Optional, Dict, List
import logging
import uuid
import json
import hashlib
import spacy
import re




label_map = {
    0: "mental wellbeing",
    1: "nutrition",
    2: "physical fitness",
    3: "invalid"
}

logging.basicConfig(level=logging.INFO, force=True)
logger = logging.getLogger(__name__)

import spacy

class SpacyEmbeddingFunction:
    def __init__(self, model_name: str = "en_core_web_lg"):
        self.nlp = spacy.load(model_name)
    
    def __call__(self, input: List[str]) -> List[List[float]]:
        """Convert list of texts into list of vectors"""
        return [self.nlp(text).vector.tolist() for text in input]

    def name(self) -> str:
        """Optional: lets Chroma validate uniqueness"""
        return "spacy_en_core_web_lg"

model_name = "en_core_web_lg"
embedding_function = SpacyEmbeddingFunction(model_name)


def load_dataset(json_path: str):
    logger.info(f"Loading dataset from {json_path}...")
    with open(json_path, "r") as f:
        return json.load(f)

def clean_text(text: str) -> str:
    """
    Cleans a string by removing digits, reducing multiple spaces to a single
    space, and removing most punctuation except for a specific set.

    Args:
        text: The input string to be cleaned.

    Returns:
        The cleaned string.
    """
    # Define a set of punctuation to keep
    KEEP_PUNCTUATION: Set[str] = {
        
    }
    
    
    remove_pattern = re.compile(rf'[^\w\s{"".join(re.escape(p) for p in KEEP_PUNCTUATION)}]')

    text = re.sub(r'\d+', '', text)
    
    cleaned_text = re.sub(remove_pattern, '', text)
    
    cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
    
    return cleaned_text.strip().lower()

# def clean_dataset(dataset_path: str):
#     data = load_dataset(dataset_path)
#     cleaned_data = []
#     SEEN_TEXT: Set[str] = set()
#     for dt in data:
#         text = dt["text"]
#         label = dt["label"]

        
#         if not isinstance(label, str):
#             label = label_map.get(label)
        
        
#         text = clean_text(text=text)
        
#         if text not in SEEN_TEXT:
#             cleaned_data.append({
#                 "text": text,
#                 "label": label
#             })
            
#             SEEN_TEXT.add(text)

#     return cleaned_data

# def save_file(filepath, data):
#     with open(filepath, "a", encoding="utf-8") as f:
#         f.write(json.dumps(data, indent=4))
#         print("data saved to file")

# dataset = clean_dataset(dataset_path="balanced_samples.json")
# save_file(filepath="cleaned_labels.json", data=dataset)

# def stable_id(text: str) -> str:
#     return hashlib.md5(text.encode("utf-8")).hexdigest()

class ChromaDB:
    def __init__(self, saving_path: str = "chroma_db", dataset_path: str = "cleaned_labels.json"):
        self.saving_path = os.path.join(os.getcwd(), saving_path)
        self.chroma_client = chromadb.PersistentClient(path=self.saving_path)
        self.collection = self.chroma_client.get_or_create_collection(
            name="known_intents",
            embedding_function=embedding_function
        )
        self.now_utc = datetime.now(timezone.utc).isoformat()
        self.dataset_path = dataset_path

    def search_chromadb(self, query: str, out_results: int = 1,
                        threshold:float=0.8,
                        where: Optional[Dict[str, str]] = None) -> Optional[Dict]:
        query=clean_text(query)
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=out_results,
                where=where
            )
            logger.info(f"Searched Result:\n {results}")
            
            best_res={}
            for doc, meta, dist in zip(results["documents"][0],
                                    results["metadatas"][0],
                                    results["distances"][0]):
                
                    best_res = {
                    "document": doc,
                    "label": meta['label'],
                    "distance": dist
                    }
   
            return best_res
        except Exception as e:
            logger.error(f"Error searching chromadb: {e}")
   
    def save_chromadb(self) -> None:
        try:
            logger.info(f"Saving into chromadb {self.dataset_path}")
            if self.collection.count() > 0:
                logger.info("Collection already has data, skipping re-insert.")
                return
            
            dataset= load_dataset(self.dataset_path)
            
            documents = [item["text"] for item in dataset]
            metadatas = [{"label": item["label"]} for item in dataset]
            ids = [str(uuid.uuid4()) for _ in dataset]

            self.collection.upsert(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

            logger.info(f"Successfully saved {len(documents)} documents to ChromaDB.")
        except Exception as e:
            logger.error(f"Error saving to chromadb: {e}")

