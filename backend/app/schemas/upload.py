"""
Backward-compatible wrapper for upload schemas.
Redirects to canonical definitions in app.schemas.ai.
"""
from app.schemas.ai import UploadResponse, TextUploadRequest, FileUploadResponse

__all__ = ["UploadResponse", "TextUploadRequest", "FileUploadResponse"]
