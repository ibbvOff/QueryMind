from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from typing import List

@dataclass
class ChatTurn:
    role: str  # "user" | "assistant"
    content: str

@dataclass
class RAGSession:
    retriever: Any
    llm: Any
    history: List[ChatTurn] = field(default_factory=list)

class SessionStore:
    def __init__(self):
        self._sessions: Dict[str, RAGSession] = {}

    def set(self, session_id: str, session: RAGSession) -> None:
        self._sessions[session_id] = session

    def get(self, session_id: str) -> Optional[RAGSession]:
        return self._sessions.get(session_id)

    def exists(self, session_id: str) -> bool:
        return session_id in self._sessions

    def delete(self, session_id: str) -> None:
        if session_id in self._sessions:
            del self._sessions[session_id]
