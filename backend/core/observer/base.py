from abc import ABC, abstractmethod
from typing import Any, Dict, List
from enum import Enum


class ProcessingEvent(Enum):
    """Types of processing events."""
    DOCUMENT_LOADED = "document_loaded"
    TEXT_EXTRACTED = "text_extracted"
    PREPROCESSING_STARTED = "preprocessing_started"
    PREPROCESSING_COMPLETED = "preprocessing_completed"
    CHUNKING_STARTED = "chunking_started"
    CHUNKING_COMPLETED = "chunking_completed"
    EMBEDDING_STARTED = "embedding_started"
    EMBEDDING_COMPLETED = "embedding_completed"
    VECTORSTORE_CREATED = "vectorstore_created"
    LLM_INITIALIZED = "llm_initialized"
    SESSION_CREATED = "session_created"
    ERROR_OCCURRED = "error_occurred"


class Observer(ABC):
    """Basic interface for observers."""
    
    @abstractmethod
    def update(self, event: ProcessingEvent, data: Dict[str, Any] = None) -> None:
        """
        Updates the observer about an event.
        
        Args:
            event: Type of event
            data: Additional data about the event
        """
        ...


class Subject(ABC):
    """Basic interface for objects that generate events."""
    
    def __init__(self):
        self._observers: List[Observer] = []
    
    def attach(self, observer: Observer) -> None:
        """Adds an observer."""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer: Observer) -> None:
        """Removes an observer."""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self, event: ProcessingEvent, data: Dict[str, Any] = None) -> None:
        """Notifies all observers about an event."""
        for observer in self._observers:
            try:
                observer.update(event, data or {})
            except Exception as e:
                # Don't allow errors in observers to stop processing
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error in observer {observer.__class__.__name__}: {e}")

