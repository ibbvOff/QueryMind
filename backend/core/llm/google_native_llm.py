import google.generativeai as genai
from .base import LLMStrategy

class GoogleNativeLLMStrategy(LLMStrategy):
    def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash", temperature: float = 0.2):
        genai.configure(api_key=api_key)
        self.model_name = model_name
        self.temperature = temperature

    def create_llm(self):
        return genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={
                "temperature": self.temperature,
            },
        )
