import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-2.5-flash")
EMBEDDING_NAME = os.getenv("EMBEDDING_NAME", "minilm")  # minilm | google
# Name of the model for Google embeddings (can be changed through .env)
GOOGLE_EMBEDDING_MODEL = os.getenv("GOOGLE_EMBEDDING_MODEL", "models/text-embedding-004")
OCR_NAME = os.getenv("OCR_NAME", "tesseract")  # tesseract (only one option for now)
