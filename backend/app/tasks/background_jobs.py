"""
Backward-compatible wrapper for background jobs.
Redirects to canonical definitions in app.tasks.embeddings.
"""
from app.tasks.embeddings import process_memory_embeddings, _update_status

__all__ = ["process_memory_embeddings", "_update_status"]
