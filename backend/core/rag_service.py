from typing import List, Dict, Any, Optional
from .vectorstore import VectorStoreBuilder
from .session_store import SessionStore, RAGSession, ChatTurn
from .document_processing.factory import get_document_factory, DocumentType
from .preprocessing.base import TextPreprocessor
from .chunking.base import ChunkingStrategy
from .embeddings.base import EmbeddingStrategy
from .llm.base import LLMStrategy
from .ocr.base import OCRStrategy
from .state.base import DocumentProcessingContext
from .state.states import LoadingState
from .observer.base import Observer


class RAGService:
    """
    Facade for RAG system, which combines all document processing components and answer generation.
    Uses patterns: Facade, Strategy, Abstract Factory, State, Observer, Dependency Injection.
    """
    
    def __init__(
        self,
        session_store: SessionStore,
        embedding_strategy: EmbeddingStrategy,
        ocr_strategy: OCRStrategy,
        llm_strategy: LLMStrategy,
        chunking_strategy: ChunkingStrategy,
        preprocessing_pipeline: TextPreprocessor,
        document_type: DocumentType = "pdf",
        observers: Optional[List[Observer]] = None,
    ):
        """
        Args:
            session_store: Session store (State pattern)
            embedding_strategy: Стратегія для embeddings (Strategy pattern)
            ocr_strategy: Strategy for OCR (Strategy pattern)
            llm_strategy: Strategy for LLM (Strategy pattern)
            chunking_strategy: Strategy for chunking (Strategy pattern)
            preprocessing_pipeline: Preprocessing pipeline (Decorator/Chain pattern)
            document_type: Type of document for processing
            observers: List of observers for monitoring (Observer pattern)
        """
        self.session_store = session_store
        self.embedding_strategy = embedding_strategy
        self.ocr_strategy = ocr_strategy
        self.llm_strategy = llm_strategy
        self.chunking_strategy = chunking_strategy
        self.preprocessing_pipeline = preprocessing_pipeline
        self.document_type = document_type
        self.observers = observers or []

    def create_session(self, session_id: str, pdf_bytes_list: List[bytes]) -> None:
        """
        Creates a new RAG session with processed documents.
        
        Uses State pattern to manage the lifecycle of the document
        and Observer pattern for monitoring progress.
        
        Processing steps (through State pattern):
        1. Loading - loading documents
        2. Extracting - extracting text (Abstract Factory + Chain of Responsibility)
        3. Preprocessing - preprocessing text (Decorator/Chain)
        4. Chunking - chunking text (Strategy)
        5. Embedding - creating embeddings (Strategy)
        6. Generating - initializing LLM (Strategy/Proxy)
        7. Completed - completion
        """
        # Creates the processing context (State pattern + Observer pattern)
        context = DocumentProcessingContext(
            ocr_strategy=self.ocr_strategy,
            preprocessing_pipeline=self.preprocessing_pipeline,
            chunking_strategy=self.chunking_strategy,
            embedding_strategy=self.embedding_strategy,
            llm_strategy=self.llm_strategy,
        )
        
        # Adds observers (Observer pattern)
        for observer in self.observers:
            context.attach(observer)
        
        # Starts processing with the Loading state
        initial_state = LoadingState(context, pdf_bytes_list)
        context.set_state(initial_state)
        
        try:
            # Starts processing (State pattern manages transitions)
            context.process()
            
            # Gets the result from the context
            if context.error:
                raise context.error
            
            if not context.session:
                raise ValueError("Session not created")
            
            # Saves the session
            self.session_store.set(session_id, context.session)
            
        except Exception as e:
            # If an error occurs, observers have already been notified through ErrorState
            raise

    def _build_prompt(self, question: str, context: str, history: List[ChatTurn]) -> str:
        history_lines = []
        for turn in history:
            prefix = "User" if turn.role == "user" else "Assistant"
            history_lines.append(f"{prefix}: {turn.content}")
        history_block = "\n".join(history_lines) if history_lines else "No previous messages."

        prompt = f"""
Ти — асистент, який відповідає на питання на основі наданого контексту документа.
Відповідай лаконічно, українською мовою. Якщо у контексті немає відповіді — скажи про це чесно.

Контекст:
{context}

Історія діалогу:
{history_block}

Питання користувача:
{question}

Відповідь асистента:
""".strip()
        return prompt

    def ask(self, session_id: str, question: str) -> Dict[str, Any]:
        session = self.session_store.get(session_id)
        if session is None:
            raise ValueError("Session not found")

        retriever = session.retriever
        llm = session.llm
        history = session.history

        # NEW WAY TO CALL RETRIEVER
        docs = retriever.invoke(question)

        context_text = (
            "\n\n".join([d.page_content for d in docs])
            if docs else "Context is missing."
        )

        prompt = self._build_prompt(question, context_text, history)

        response = llm.generate_content(prompt)
        answer = response.text

        history.append(ChatTurn(role="user", content=question))
        history.append(ChatTurn(role="assistant", content=answer))

        return {
            "answer": answer,
            "chat_history": [
                {"role": t.role, "content": t.content} for t in history
            ],
        }

