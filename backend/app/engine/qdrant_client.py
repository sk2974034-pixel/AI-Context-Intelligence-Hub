"""
Backward-compatible wrapper for Qdrant client.
Redirects to canonical definitions in app.engine.qdrant.
"""
from app.engine.qdrant import QdrantEngine, QdrantSearchResult

class QdrantClientWrapper(QdrantEngine):
    pass

__all__ = ["QdrantEngine", "QdrantClientWrapper", "QdrantSearchResult"]
