from typing import List
from .base import DocumentProcessingState, DocumentProcessingContext
from ..observer.base import ProcessingEvent


class LoadingState(DocumentProcessingState):
    """State of loading documents."""
    
    def __init__(self, context: DocumentProcessingContext, pdf_bytes_list: List[bytes]):
        super().__init__(context)
        context.pdf_bytes_list = pdf_bytes_list
    
    def process(self) -> None:
        """Loads documents."""
        self.context.notify(ProcessingEvent.DOCUMENT_LOADED, {
            "files_count": len(self.context.pdf_bytes_list),
        })
        
        # Move to text extraction
        # Use globals() to access classes in the same module
        ExtractingState = globals()['ExtractingState']
        self.context.set_state(ExtractingState(self.context))
        self.context.process()
    
    def get_state_name(self) -> str:
        return "Loading"


class ExtractingState(DocumentProcessingState):
    """State of extracting text from documents."""
    
    def process(self) -> None:
        """Extracts text from documents."""
        from ..document_processing.factory import get_document_factory
        
        # Use the factory to create a reader
        factory = get_document_factory("pdf", self.context.ocr_strategy)
        reader = factory.create_reader()
        
        try:
            text = reader.read(self.context.pdf_bytes_list)
            
            if not text or not text.strip():
                raise ValueError("Unable to extract text from documents.")
            
            self.context.extracted_text = text
            
            self.context.notify(ProcessingEvent.TEXT_EXTRACTED, {
                "text_length": len(text),
            })
            
            # Move to preprocessing
            PreprocessingState = globals()['PreprocessingState']
            self.context.set_state(PreprocessingState(self.context))
            self.context.process()
            
        except Exception as e:
            ErrorState = globals()['ErrorState']
            self.context.error = e
            self.context.set_state(ErrorState(self.context))
            self.context.process()
    
    def get_state_name(self) -> str:
        return "Extracting"


class PreprocessingState(DocumentProcessingState):
    """State of preprocessing text."""
    
    def process(self) -> None:
        """Processes text."""
        self.context.notify(ProcessingEvent.PREPROCESSING_STARTED)
        
        try:
            clean_text = self.context.preprocessing_pipeline.process(self.context.extracted_text)
            self.context.clean_text = clean_text
            
            self.context.notify(ProcessingEvent.PREPROCESSING_COMPLETED, {
                "original_length": len(self.context.extracted_text),
                "cleaned_length": len(clean_text),
            })
            
            # Move to chunking
            ChunkingState = globals()['ChunkingState']
            self.context.set_state(ChunkingState(self.context))
            self.context.process()
            
        except Exception as e:
            ErrorState = globals()['ErrorState']
            self.context.error = e
            self.context.set_state(ErrorState(self.context))
            self.context.process()
    
    def get_state_name(self) -> str:
        return "Preprocessing"


class ChunkingState(DocumentProcessingState):
    """State of chunking text."""
    
    def process(self) -> None:
        """Chunks text."""
        self.context.notify(ProcessingEvent.CHUNKING_STARTED)
        
        try:
            chunks = self.context.chunking_strategy.split(self.context.clean_text)
            self.context.chunks = chunks
            
            self.context.notify(ProcessingEvent.CHUNKING_COMPLETED, {
                "chunks_count": len(chunks),
            })
            
            # Move to embeddings
            from .states import EmbeddingState
            self.context.set_state(EmbeddingState(self.context))
            self.context.process()
            
        except Exception as e:
            from .states import ErrorState
            self.context.error = e
            self.context.set_state(ErrorState(self.context))
            self.context.process()
    
    def get_state_name(self) -> str:
        return "Chunking"


class EmbeddingState(DocumentProcessingState):
    """State of creating embeddings and vectorstore."""
    
    def process(self) -> None:
        """Creates embeddings and vectorstore."""
        self.context.notify(ProcessingEvent.EMBEDDING_STARTED)
        
        try:
            from ..vectorstore import VectorStoreBuilder
            
            embeddings = self.context.embedding_strategy.create_model()
            self.context.embeddings = embeddings
            
            vectorstore = VectorStoreBuilder.from_texts(self.context.chunks, embeddings)
            self.context.vectorstore = vectorstore
            self.context.retriever = vectorstore.as_retriever()
            
            self.context.notify(ProcessingEvent.EMBEDDING_COMPLETED, {
                "chunks_count": len(self.context.chunks),
            })
            
            self.context.notify(ProcessingEvent.VECTORSTORE_CREATED)
            
            # Move to initializing LLM
            GeneratingState = globals()['GeneratingState']
            self.context.set_state(GeneratingState(self.context))
            self.context.process()
            
        except Exception as e:
            ErrorState = globals()['ErrorState']
            self.context.error = e
            self.context.set_state(ErrorState(self.context))
            self.context.process()
    
    def get_state_name(self) -> str:
        return "Embedding"


class RetrievalState(DocumentProcessingState):
    """State of searching relevant fragments (used during ask)."""
    
    def process(self) -> None:
        """Searches relevant fragments."""
        # This state is used during ask, not during create_session
        pass
    
    def get_state_name(self) -> str:
        return "Retrieval"


class GeneratingState(DocumentProcessingState):
    """State of initializing LLM and creating session."""
    
    def process(self) -> None:
        """Initializes LLM and creates session."""
        try:
            llm = self.context.llm_strategy.create_llm()
            self.context.llm = llm
            
            self.context.notify(ProcessingEvent.LLM_INITIALIZED)
            
            # Creates session
            from ..session_store import RAGSession
            session = RAGSession(
                retriever=self.context.retriever,
                llm=self.context.llm,
            )
            self.context.session = session
            
            self.context.notify(ProcessingEvent.SESSION_CREATED, {
                "chunks_count": len(self.context.chunks),
            })
            
            # Move to completion
            CompletedState = globals()['CompletedState']
            self.context.set_state(CompletedState(self.context))
            
        except Exception as e:
            ErrorState = globals()['ErrorState']
            self.context.error = e
            self.context.set_state(ErrorState(self.context))
            self.context.process()
    
    def get_state_name(self) -> str:
        return "Generating"


class CompletedState(DocumentProcessingState):
    """State of successful completion of processing."""
    
    def process(self) -> None:
        """Processing completed."""
        pass
    
    def get_state_name(self) -> str:
        return "Completed"


class ErrorState(DocumentProcessingState):
    """State of processing error."""
    
    def process(self) -> None:
        """Processes error."""
        self.context.notify(ProcessingEvent.ERROR_OCCURRED, {
            "error": str(self.context.error) if self.context.error else "Unknown error",
        })
        # Throws error further
        if self.context.error:
            raise self.context.error
    
    def get_state_name(self) -> str:
        return "Error"

