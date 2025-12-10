import logging
from typing import Dict, Any
from .base import Observer, ProcessingEvent

logger = logging.getLogger(__name__)


class ProgressObserver(Observer):
    """
    Observer that tracks the progress of document processing.
    Can be used for UI progress indicators.
    """
    
    def __init__(self):
        self.current_stage: str = ""
        self.progress_percentage: float = 0.0
        self.stage_history: list = []
    
    def update(self, event: ProcessingEvent, data: Dict[str, Any] = None) -> None:
        """Updates the progress based on an event."""
        data = data or {}
        
        # Determine the current stage and progress
        stage_mapping = {
            ProcessingEvent.DOCUMENT_LOADED: ("Loading", 10),
            ProcessingEvent.TEXT_EXTRACTED: ("Text extraction", 30),
            ProcessingEvent.PREPROCESSING_STARTED: ("Preprocessing", 40),
            ProcessingEvent.PREPROCESSING_COMPLETED: ("Preprocessing", 50),
            ProcessingEvent.CHUNKING_STARTED: ("Chunking", 60),
            ProcessingEvent.CHUNKING_COMPLETED: ("Chunking", 70),
            ProcessingEvent.EMBEDDING_STARTED: ("Creating embeddings", 75),
            ProcessingEvent.EMBEDDING_COMPLETED: ("Creating embeddings", 85),
            ProcessingEvent.VECTORSTORE_CREATED: ("Creating vectorstore", 90),
            ProcessingEvent.LLM_INITIALIZED: ("Initializing LLM", 95),
            ProcessingEvent.SESSION_CREATED: ("Completed", 100),
            ProcessingEvent.ERROR_OCCURRED: ("Error", 0),
        }
        
        if event in stage_mapping:
            stage_name, percentage = stage_mapping[event]
            self.current_stage = stage_name
            self.progress_percentage = percentage
            
            # Save history
            self.stage_history.append({
                "event": event.value,
                "stage": stage_name,
                "percentage": percentage,
                "data": data,
            })
            
            logger.info(f"Progress: {stage_name} ({percentage}%)")
            
            # Log additional information if there is any
            if data:
                if "chunks_count" in data:
                    logger.info(f"Created {data['chunks_count']} chunks")
                if "error" in data:
                    logger.error(f"Error: {data['error']}")
    
    def get_progress(self) -> Dict[str, Any]:
        """Returns the current progress."""
        return {
            "stage": self.current_stage,
            "percentage": self.progress_percentage,
            "history": self.stage_history,
        }

