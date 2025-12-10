from abc import ABC, abstractmethod
from typing import Any, Dict, List
from ..observer.base import Subject, ProcessingEvent

class DocumentProcessingState(ABC):
    """Basic class for document processing states."""
    
    def __init__(self, context: 'DocumentProcessingContext'):
        self.context = context
    
    @abstractmethod
    def process(self) -> None:
        """Processes in the current state."""
        ...
    
    @abstractmethod
    def get_state_name(self) -> str:
        """Returns the name of the state."""
        ...


class DocumentProcessingContext(Subject):
    """
    Context that manages the states of document processing.
    Uses the State pattern to manage the lifecycle of the document.
    """
    
    def __init__(
        self,
        ocr_strategy=None,
        preprocessing_pipeline=None,
        chunking_strategy=None,
        embedding_strategy=None,
        llm_strategy=None,
    ):
        super().__init__()
        self._state: DocumentProcessingState = None
        self.pdf_bytes_list: List[bytes] = []
        self.extracted_text: str = ""
        self.clean_text: str = ""
        self.chunks: List[str] = []
        self.embeddings: Any = None
        self.vectorstore: Any = None
        self.retriever: Any = None
        self.llm: Any = None
        self.session: Any = None
        self.error: Exception = None
        
        # Dependencies for states
        self.ocr_strategy = ocr_strategy
        self.preprocessing_pipeline = preprocessing_pipeline
        self.chunking_strategy = chunking_strategy
        self.embedding_strategy = embedding_strategy
        self.llm_strategy = llm_strategy
    
    def set_state(self, state: DocumentProcessingState) -> None:
        """Sets a new state."""
        old_state_name = self._state.get_state_name() if self._state else "None"
        self._state = state
        new_state_name = state.get_state_name()
        
        # Log the state change
        import logging
        logger = logging.getLogger(__name__)
        logger.debug(f"State transition: {old_state_name} -> {new_state_name}")
    
    def process(self) -> None:
        """Delegates processing to the current state."""
        if self._state:
            self._state.process()
        else:
            raise RuntimeError("No state set in context")
    
    def get_current_state_name(self) -> str:
        """Returns the name of the current state."""
        if self._state:
            return self._state.get_state_name()
        return "None"

