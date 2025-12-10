from abc import ABC, abstractmethod
from langchain_core.embeddings import Embeddings


class EmbeddingStrategy(ABC):
    @abstractmethod
    def create_model(self) -> Embeddings:
        ...
