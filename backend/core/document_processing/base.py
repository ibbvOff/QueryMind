from abc import ABC, abstractmethod
from typing import List


class DocumentReader(ABC):
    """Document reading strategy. Returns the continuous text"""
    @abstractmethod
    def read(self, files: List[bytes]) -> str:
        ...


class DocumentProcessingFactory(ABC):
    """Abstract Factory for creating a reader for a specific document type"""
    @abstractmethod
    def create_reader(self) -> DocumentReader:
        ...
