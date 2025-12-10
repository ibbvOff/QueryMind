from abc import ABC, abstractmethod

class LLMStrategy(ABC):
    @abstractmethod
    def create_llm(self):
        """
        Returns the LLM object (in our case google.generativeai.GenerativeModel)
        """
        ...
