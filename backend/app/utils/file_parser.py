"""
Backward-compatible wrapper for file parsing.
Redirects to canonical definitions in app.engine.document_parser.
"""
from app.engine.document_parser import DocumentParser, parse_file

__all__ = ["DocumentParser", "parse_file"]
