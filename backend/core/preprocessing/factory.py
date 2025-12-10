from typing import Optional
from .base import TextPreprocessor
from .decorators import (
    BasePreprocessor,
    LowercasePreprocessor,
    StripPreprocessor,
    NormalizeSpacesPreprocessor,
    RemoveHTMLPreprocessor,
)

def create_preprocessing_pipeline(
    lowercase: bool = False,
    strip: bool = True,
    normalize_spaces: bool = True,
    remove_html: bool = True,
) -> TextPreprocessor:
    """
    Factory for creating a preprocessing pipeline with the Decorator/Chain pattern.
    
    Args:
        lowercase: Whether to convert text to lowercase
        strip: Whether to remove spaces at the beginning/end
        normalize_spaces: Whether to normalize multiple spaces
        remove_html: Whether to remove HTML tags
        
    Returns:
        TextPreprocessor with the configured pipeline
    """
    pipeline: TextPreprocessor = BasePreprocessor()
    
    # Add decorators in reverse order (last added first)
    if remove_html:
        pipeline = RemoveHTMLPreprocessor(pipeline)
    
    if normalize_spaces:
        pipeline = NormalizeSpacesPreprocessor(pipeline)
    
    if strip:
        pipeline = StripPreprocessor(pipeline)
    
    if lowercase:
        pipeline = LowercasePreprocessor(pipeline)
    
    return pipeline

