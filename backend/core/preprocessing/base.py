from abc import ABC, abstractmethod

class TextPreprocessor(ABC):
    """Basic interface for text preprocessors (Decorator/Chain pattern)."""
    
    @abstractmethod
    def process(self, text: str) -> str:
        """
        Processes text and returns a cleaned result.
        
        Args:
            text: Input text for processing
            
        Returns:
            Processed text
        """
        ...

