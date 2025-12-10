from typing import List
from io import BytesIO
from PyPDF2 import PdfReader
from .base import DocumentReader
from ..ocr.base import OCRStrategy


class PdfTextLayerReader(DocumentReader):
    """Reads only the text layer of PDF through PyPDF2."""

    def read(self, files: List[bytes]) -> str:
        full_text = ""
        for pdf_bytes in files:
            bio = BytesIO(pdf_bytes)
            reader = PdfReader(bio)
            for page in reader.pages:
                page_text = page.extract_text() or ""
                if page_text:
                    full_text += page_text + "\n"
        return full_text


class PdfOCRReader(DocumentReader):
    """Reads PDF through OCR strategy (Tesseract)."""

    def __init__(self, ocr_strategy: OCRStrategy):
        self.ocr_strategy = ocr_strategy

    def read(self, files: List[bytes]) -> str:
        return self.ocr_strategy.extract_text(files)


class ChainHandler(DocumentReader):
    """
    Base class for handlers in the chain of responsibility (Chain of Responsibility).
    Each handler can process the request or pass it to the next one.
    """
    
    def __init__(self, next_handler: 'ChainHandler' = None):
        self.next_handler = next_handler
    
    def read(self, files: List[bytes]) -> str:
        """
        Tries to process the request. If not successful, passes it to the next handler.
        """
        result = self._handle(files)
        
        if result and self._can_handle_result(result):
            return result
        
        if self.next_handler:
            return self.next_handler.read(files)
        
        return result or ""
    
    def _handle(self, files: List[bytes]) -> str:
        """Internal processing logic. Must be overridden in subclasses."""
        raise NotImplementedError("Subclasses must implement _handle")
    
    def _can_handle_result(self, result: str) -> bool:
        """Checks if the result is good enough for this handler."""
        return bool(result and result.strip())


class PdfTextLayerHandler(ChainHandler):
    """
    Handler that reads the text layer of PDF.
    First in the chain - tries to read the text layer first.
    """
    
    def _handle(self, files: List[bytes]) -> str:
        full_text = ""
        for pdf_bytes in files:
            bio = BytesIO(pdf_bytes)
            reader = PdfReader(bio)
            for page in reader.pages:
                page_text = page.extract_text() or ""
                if page_text:
                    full_text += page_text + "\n"
        return full_text
    
    def _can_handle_result(self, result: str) -> bool:
        """The text layer is considered sufficient if it has at least 50 characters."""
        return bool(result and len(result.strip()) >= 50)


class PdfOCRHandler(ChainHandler):
    """
    Handler that reads PDF through OCR.
    Last in the chain - used as fallback.
    """
    
    def __init__(self, ocr_strategy: OCRStrategy, next_handler: ChainHandler = None):
        super().__init__(next_handler)
        self.ocr_strategy = ocr_strategy
    
    def _handle(self, files: List[bytes]) -> str:
        return self.ocr_strategy.extract_text(files)
    
    def _can_handle_result(self, result: str) -> bool:
        """OCR is always considered the last option."""
        return bool(result and result.strip())


class FallbackPdfReader(DocumentReader):
    """
    Chain of responsibility (Chain of Responsibility):
    1) try the main reader (text layer)
    2) if the text is not enough - use OCR reader as fallback
    
    This class remains for backward compatibility.
    Internally uses Chain of Responsibility through ChainHandler.
    """

    def __init__(self, main_reader: DocumentReader, fallback_reader: DocumentReader, min_length: int = 50):
        # Create a chain of handlers
        ocr_strategy = None
        if isinstance(fallback_reader, PdfOCRReader):
            ocr_strategy = fallback_reader.ocr_strategy
        
        ocr_handler = PdfOCRHandler(ocr_strategy=ocr_strategy) if ocr_strategy else None
        
        # If main_reader is PdfTextLayerReader, create a handler
        if isinstance(main_reader, PdfTextLayerReader):
            self.chain = PdfTextLayerHandler(next_handler=ocr_handler)
        else:
            # For backward compatibility
            self.main_reader = main_reader
            self.fallback_reader = fallback_reader
            self.min_length = min_length
            self.chain = None

    def read(self, files: List[bytes]) -> str:
        if self.chain:
            # Use the chain
            return self.chain.read(files)
        else:
            # Old way for backward compatibility
            text = self.main_reader.read(files)
            if text and len(text.strip()) >= self.min_length:
                return text
            return self.fallback_reader.read(files)
