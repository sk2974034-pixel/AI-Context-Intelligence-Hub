"""
Backward-compatible wrapper for chunking.
Redirects to canonical definitions in app.engine.chunking.
"""
from app.engine.chunking import ChunkingEngine

class Chunker(ChunkingEngine):
    pass

__all__ = ["ChunkingEngine", "Chunker"]
