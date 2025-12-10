from abc import ABC, abstractmethod
from typing import List


class ChunkingStrategy(ABC):
    """A basic interface for text chunking strategies."""
    
    @abstractmethod
    def split(self, text: str) -> List[str]:
        """
        Splits text into chunks.
        
        Args:
            text: Input text for splitting
            
        Returns:
            List of text chunks
        """
        ...

