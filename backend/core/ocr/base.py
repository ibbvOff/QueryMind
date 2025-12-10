from abc import ABC, abstractmethod
from typing import List


class OCRStrategy(ABC):
    @abstractmethod
    def extract_text(self, pdf_bytes_list: List[bytes]) -> str:
        ...
