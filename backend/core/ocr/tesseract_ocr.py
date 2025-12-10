from typing import List
from pdf2image import convert_from_bytes
import pytesseract

from .base import OCRStrategy

class TesseractOCRStrategy(OCRStrategy):
    def extract_text(self, pdf_bytes_list: List[bytes]) -> str:
        full_text = ""
        for pdf_bytes in pdf_bytes_list:
            pages = convert_from_bytes(pdf_bytes)
            for page in pages:
                text = pytesseract.image_to_string(page)
                full_text += text + "\n"
        return full_text
