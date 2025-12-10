from typing import List
from io import BytesIO
from PyPDF2 import PdfReader

def extract_text_from_pdf_textlayer(pdf_bytes_list: List[bytes]) -> str:
    full_text = ""
    for pdf_bytes in pdf_bytes_list:
        bio = BytesIO(pdf_bytes)
        reader = PdfReader(bio)
        for page in reader.pages:
            page_text = page.extract_text() or ""
            if page_text:
                full_text += page_text + "\n"
    return full_text
