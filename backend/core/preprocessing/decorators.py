import re
from typing import Optional
from .base import TextPreprocessor


class BasePreprocessor(TextPreprocessor):
    """
    Starting point of the chain. 
    This is the 'core', which simply takes text and returns it (or does basic cleaning).
    """
    def process(self, text: str) -> str:
        return text

# BASE DECORATOR (Base Decorator)
class TextDecorator(TextPreprocessor):
    """
    Intermediate class that stores a reference to the next element (inner).
    It implements the DRY principle (Don't Repeat Yourself).
    """
    def __init__(self, inner: TextPreprocessor):
        self.inner = inner

    def process(self, text: str) -> str:
        # Delegate processing to the embedded component
        return self.inner.process(text)

# CONCRETE DECORATORS
class LowercasePreprocessor(TextDecorator):
    def process(self, text: str) -> str:
        # 1. Call the parent method (which will call self.inner.process)
        processed_text = super().process(text)
        # 2. Add our behavior
        return processed_text.lower()


class StripPreprocessor(TextDecorator):
    def process(self, text: str) -> str:
        processed_text = super().process(text)
        return processed_text.strip()


class NormalizeSpacesPreprocessor(TextDecorator):
    def process(self, text: str) -> str:
        processed_text = super().process(text)
        return re.sub(r'\s+', ' ', processed_text)


class RemoveHTMLPreprocessor(TextDecorator):
    def process(self, text: str) -> str:
        processed_text = super().process(text)
        return re.sub(r'<[^>]+>', '', processed_text)

