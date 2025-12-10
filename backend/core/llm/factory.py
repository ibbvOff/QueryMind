from .base import LLMStrategy
from .google_native_llm import GoogleNativeLLMStrategy
from ...config import GOOGLE_API_KEY, GEMINI_MODEL_NAME


def get_llm_strategy(name: str) -> LLMStrategy:
    if name == "gemini-native":
        if not GOOGLE_API_KEY:
            raise RuntimeError("GOOGLE_API_KEY is required for LLM")
        return GoogleNativeLLMStrategy(api_key=GOOGLE_API_KEY, model_name=GEMINI_MODEL_NAME)
    raise ValueError(f"Unknown LLM strategy: {name}")
