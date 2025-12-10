import logging
from typing import Optional
from .base import LLMStrategy

logger = logging.getLogger(__name__)

class LLMProxy(LLMStrategy):
    """
    Proxy for LLM, which adds non-functional behaviors:
    - Logging requests and responses
    - Error handling with retries
    - Rate limiting (can be added in the future)
    """
    
    def __init__(self, inner: LLMStrategy, max_retries: int = 3):
        """
        Args:
            inner: Inner LLM strategy
            max_retries: Maximum number of retries on error
        """
        self.inner = inner
        self.max_retries = max_retries
    
    def create_llm(self):
        """Creates LLM with proxy wrapper."""
        llm = self.inner.create_llm()
        return ProxiedLLM(llm, max_retries=self.max_retries)


class ProxiedLLM:
    """Wrapper around LLM with additional functionality."""
    
    def __init__(self, llm, max_retries: int = 3):
        self.llm = llm
        self.max_retries = max_retries
    
    def generate_content(self, prompt: str) -> any:
        """
        Generates content with logging and error handling.
        
        Args:
            prompt: Prompt for generation
            
        Returns:
            Response from LLM (object with .text method)
        """
        logger.info(f"Generating content with prompt length: {len(prompt)} characters")
        
        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                response = self.llm.generate_content(prompt)
                
                # Check if there is a response and if it has text
                if response is None:
                    raise ValueError("LLM returned None response")
                
                # Gemini can return different types of responses
                if hasattr(response, 'text'):
                    answer_text = response.text
                    if answer_text:
                        logger.info(f"Successfully generated response (length: {len(answer_text)} characters)")
                        return response
                    else:
                        logger.warning("LLM returned empty text")
                        raise ValueError("Empty text in response")
                elif hasattr(response, 'candidates') and response.candidates:
                    # Alternative way to get text
                    if hasattr(response.candidates[0], 'content'):
                        content = response.candidates[0].content
                        if hasattr(content, 'parts') and content.parts:
                            text = content.parts[0].text
                            logger.info(f"Successfully generated response (length: {len(text)} characters)")
                            return response
                
                logger.warning("LLM returned response without valid text attribute")
                raise ValueError("Response does not contain valid text")
                    
            except Exception as e:
                last_error = e
                logger.warning(f"Attempt {attempt}/{self.max_retries} failed: {str(e)}")
                
                if attempt < self.max_retries:
                    # Exponential backoff before retrying
                    import time
                    time.sleep(0.5 * attempt)
                else:
                    logger.error(f"All {self.max_retries} attempts failed")
                    raise RuntimeError(f"Failed to generate content after {self.max_retries} attempts: {str(last_error)}")
        
        raise RuntimeError(f"Failed to generate content: {str(last_error)}")

