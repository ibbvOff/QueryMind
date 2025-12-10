from .base import EmbeddingStrategy
from .huggingface_embedding import HuggingFaceEmbeddingStrategy
from .google_embedding import GoogleEmbeddingStrategy
from ...config import GOOGLE_API_KEY, GOOGLE_EMBEDDING_MODEL


def get_embedding_strategy(name: str) -> EmbeddingStrategy:
    if name == "minilm":
        return HuggingFaceEmbeddingStrategy()
    if name == "google":
        if not GOOGLE_API_KEY:
            raise RuntimeError("GOOGLE_API_KEY required for Google embeddings")
        return GoogleEmbeddingStrategy(api_key=GOOGLE_API_KEY, model_name=GOOGLE_EMBEDDING_MODEL)
    raise ValueError(f"Unknown embedding strategy: {name}")
