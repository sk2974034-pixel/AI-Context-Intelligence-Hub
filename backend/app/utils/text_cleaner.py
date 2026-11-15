"""
Backward-compatible wrapper for text cleaning.
Redirects to canonical definitions in app.engine.text_cleaner.
"""
from app.engine.text_cleaner import TextCleaner, clean_text

__all__ = ["TextCleaner", "clean_text"]
