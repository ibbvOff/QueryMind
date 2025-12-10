import logging
from typing import Dict, Any, List
from datetime import datetime
from .base import Observer, ProcessingEvent

logger = logging.getLogger(__name__)


class MetricsObserver(Observer):
    """
    Observer that collects metrics for document processing.
    Accumulates statistics for performance analysis.
    """
    
    def __init__(self):
        self.metrics: List[Dict[str, Any]] = []
        self.current_session: Dict[str, Any] = {}
        self.start_time: datetime = None
    
    def update(self, event: ProcessingEvent, data: Dict[str, Any] = None) -> None:
        """Updates metrics based on an event."""
        data = data or {}
        
        if event == ProcessingEvent.DOCUMENT_LOADED:
            self.start_time = datetime.now()
            self.current_session = {
                "start_time": self.start_time,
                "events": [],
            }
        
        if self.current_session:
            event_record = {
                "event": event.value,
                "timestamp": datetime.now(),
                "data": data,
            }
            self.current_session["events"].append(event_record)
        
        if event == ProcessingEvent.SESSION_CREATED:
            if self.start_time:
                duration = (datetime.now() - self.start_time).total_seconds()
                self.current_session["duration"] = duration
                self.current_session["end_time"] = datetime.now()
                
                # Save session metrics
                self.metrics.append(self.current_session.copy())
                
                logger.info(f"Session metrics: duration={duration:.2f}s, events={len(self.current_session['events'])}")
        
        if event == ProcessingEvent.ERROR_OCCURRED:
            if self.current_session:
                self.current_session["error"] = data.get("error", "Unknown error")
                self.current_session["end_time"] = datetime.now()
                if self.start_time:
                    duration = (datetime.now() - self.start_time).total_seconds()
                    self.current_session["duration"] = duration
    
    def get_metrics(self) -> List[Dict[str, Any]]:
        """Returns all collected metrics."""
        return self.metrics.copy()
    
    def get_last_session_metrics(self) -> Dict[str, Any]:
        """Returns metrics of the last session."""
        if self.metrics:
            return self.metrics[-1]
        return {}

