try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings

from .base import EmbeddingStrategy

class HuggingFaceEmbeddingStrategy(EmbeddingStrategy):
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name

    def create_model(self):
        return HuggingFaceEmbeddings(model_name=self.model_name)
