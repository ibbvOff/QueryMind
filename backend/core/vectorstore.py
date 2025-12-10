from langchain_community.vectorstores import FAISS
from langchain_core.embeddings import Embeddings
from typing import List

class VectorStoreBuilder:
    @staticmethod
    def from_texts(texts: List[str], embeddings: Embeddings) -> FAISS:
        return FAISS.from_texts(texts=texts, embedding=embeddings)
