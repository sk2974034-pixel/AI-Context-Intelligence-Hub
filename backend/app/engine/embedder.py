"""
Backward-compatible wrapper for embedding generation.
Redirects to canonical definitions in app.engine.embeddings.
"""
from typing import List
from app.engine.embeddings import EmbeddingEngine

class Embedder:
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        return EmbeddingEngine.generate_embeddings_batch(texts)

__all__ = ["EmbeddingEngine", "Embedder"]
