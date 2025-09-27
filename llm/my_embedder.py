from sentence_transformers import SentenceTransformer

# Load Sentence-BERT model
bert_model = SentenceTransformer("all-MiniLM-L6-v2")

class BERTEmbeddingFunction():
    def __init__(self, model=bert_model):
        self.model = model

    def __call__(self, texts):
        return self.model.encode(texts, show_progress_bar=True)
