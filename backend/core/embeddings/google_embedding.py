from typing import List
import google.generativeai as genai
from langchain_core.embeddings import Embeddings

from .base import EmbeddingStrategy


class GoogleGeckoEmbeddings(Embeddings):
    def __init__(self, api_key: str, model: str = "models/text-embedding-004"):
        genai.configure(api_key=api_key)
        self.model = model
        self._verified_model = None  # Cache the verified model name

    def _get_working_model(self, content: str, task_type: str):
        """Tries to find a working model by trying different model name variants."""
        if self._verified_model:
            return self._verified_model
        
        # List of possible model names to try
        model_variants = [
            self.model,  # Original name
            self.model.replace("models/", ""),  # Without prefix
            "text-embedding-004",  # Just name
            "models/embedding-001",  # Old name
        ]
        
        for model_name in model_variants:
            try:
                res = genai.embed_content(
                    model=model_name,
                    content=content,
                    task_type=task_type,
                )
                # If successful - save the name
                self._verified_model = model_name
                return res
            except Exception as e:
                if "not found" not in str(e).lower() and "not supported" not in str(e).lower():
                    # If this is not a "not found" error, raise an error
                    raise e
                continue
        
        # If no model worked
        raise ValueError(
            f"Failed to find a working embeddings model. "
            f"Tried: {', '.join(model_variants)}. "
            f"Check available models through genai.list_models()"
        )

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        vectors = []
        for t in texts:
            res = self._get_working_model(t, "retrieval_document")
            vectors.append(res["embedding"])
        return vectors

    def embed_query(self, text: str) -> List[float]:
        res = self._get_working_model(text, "retrieval_query")
        return res["embedding"]


class GoogleEmbeddingStrategy(EmbeddingStrategy):
    def __init__(self, api_key: str, model_name: str = "models/text-embedding-004"):
        self.api_key = api_key
        self.model_name = model_name

    def create_model(self) -> Embeddings:
        return GoogleGeckoEmbeddings(api_key=self.api_key, model=self.model_name)
