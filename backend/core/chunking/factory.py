from typing import Literal
from .base import ChunkingStrategy
from .simple_chunking import SimpleChunkingStrategy


ChunkingStrategyName = Literal["simple"]


def get_chunking_strategy(
    name: ChunkingStrategyName = "simple",
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> ChunkingStrategy:
    """
    Factory for creating a text chunking strategy.
    
    Args:
        name: Name of the strategy ("simple")
        chunk_size: Chunk size
        chunk_overlap: Overlap between chunks
        
    Returns:
        ChunkingStrategy
    """
    if name == "simple":
        return SimpleChunkingStrategy(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
    
    raise ValueError(f"Unknown chunking strategy: {name}")

