from typing import Optional
from .base import OCRStrategy
from .tesseract_ocr import TesseractOCRStrategy


def get_ocr_strategy(name: str, google_api_key: Optional[str] = None) -> OCRStrategy:
    if name == "tesseract":
        return TesseractOCRStrategy()
    # Place for Google OCR, if you want to add it
    raise ValueError(f"Unknown OCR strategy: {name}")
