from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import uuid

from .config import GOOGLE_API_KEY, EMBEDDING_NAME, OCR_NAME
from .core.session_store import SessionStore
from .core.embeddings.factory import get_embedding_strategy
from .core.ocr.factory import get_ocr_strategy
from .core.llm.factory import get_llm_strategy
from .core.llm.proxy import LLMProxy
from .core.chunking.factory import get_chunking_strategy
from .core.preprocessing.factory import create_preprocessing_pipeline
from .core.rag_service import RAGService

if not GOOGLE_API_KEY:
    raise RuntimeError("GOOGLE_API_KEY not specified in .env")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialization of components with Dependency Injection
session_store = SessionStore()
embedding_strategy = get_embedding_strategy(EMBEDDING_NAME)
ocr_strategy = get_ocr_strategy(OCR_NAME, google_api_key=GOOGLE_API_KEY)

# LLM Strategy with Proxy for logging and error handling
base_llm_strategy = get_llm_strategy("gemini-native")
llm_strategy = LLMProxy(inner=base_llm_strategy, max_retries=3)

# Chunking strategy
chunking_strategy = get_chunking_strategy("simple", chunk_size=1000, chunk_overlap=200)

# Preprocessing pipeline (Decorator/Chain pattern)
preprocessing_pipeline = create_preprocessing_pipeline(
    lowercase=False,  # Don't convert to lowercase, to keep the structure
    strip=True,
    normalize_spaces=True,
    remove_html=True,
)

# Observers (observer pattern)
from .core.observer import ProgressObserver, MetricsObserver
progress_observer = ProgressObserver()
metrics_observer = MetricsObserver()
observers = [progress_observer, metrics_observer]

# RAG service (facade pattern)
rag_service = RAGService(
    session_store=session_store,
    embedding_strategy=embedding_strategy,
    ocr_strategy=ocr_strategy,
    llm_strategy=llm_strategy,
    chunking_strategy=chunking_strategy,
    preprocessing_pipeline=preprocessing_pipeline,
    document_type="pdf",
    observers=observers,
)


@app.post("/process")
async def process_documents(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    pdf_bytes_list = [await f.read() for f in files]
    session_id = str(uuid.uuid4())

    try:
        rag_service.create_session(session_id, pdf_bytes_list)
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"session_id": session_id}


@app.post("/ask")
async def ask_question(session_id: str, question: str):
    try:
        result = rag_service.ask(session_id, question)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
