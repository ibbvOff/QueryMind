from typing import Literal

from .base import DocumentProcessingFactory, DocumentReader
from .pdf_readers import (
    PdfTextLayerReader, 
    PdfOCRReader, 
    FallbackPdfReader,
    ChainHandler,
    PdfTextLayerHandler,
    PdfOCRHandler,
)
from ..ocr.base import OCRStrategy

DocumentType = Literal["pdf"]  # in the future we can add "image", "docx"

class PdfDocumentProcessingFactory(DocumentProcessingFactory):
    """
    Factory that collects the correct reader for PDF.
    Uses Chain of Responsibility pattern for fallback mechanism.
    """

    def __init__(self, ocr_strategy: OCRStrategy):
        self.ocr_strategy = ocr_strategy

    def create_reader(self) -> DocumentReader:
        # Create a chain of handlers (Chain of Responsibility)
        # 1. OCR handler (last in the chain)
        ocr_handler = PdfOCRHandler(ocr_strategy=self.ocr_strategy)
        
        # 2. Text layer handler (first in the chain)
        text_handler = PdfTextLayerHandler(next_handler=ocr_handler)
        
        # Return through FallbackPdfReader for backward compatibility
        # But internally uses Chain of Responsibility
        text_reader = PdfTextLayerReader()
        ocr_reader = PdfOCRReader(self.ocr_strategy)
        return FallbackPdfReader(main_reader=text_reader, fallback_reader=ocr_reader, min_length=50)


def get_document_factory(doc_type: DocumentType, ocr_strategy: OCRStrategy) -> DocumentProcessingFactory:
    if doc_type == "pdf":
        return PdfDocumentProcessingFactory(ocr_strategy)
    raise ValueError(f"Unknown document type: {doc_type}")
