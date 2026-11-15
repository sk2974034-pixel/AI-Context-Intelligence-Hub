import logging
import sys
import time
from contextlib import contextmanager
from typing import Any, Dict, Optional

def setup_logging() -> logging.Logger:
    logger = logging.getLogger("app")
    logger.setLevel(logging.INFO)
    
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    handler.setFormatter(formatter)
    
    if not logger.handlers:
        logger.addHandler(handler)
        
    return logger

logger = setup_logging()

class AILogger:
    """Structured logging helpers for Phase 4 Memory Processing Engine."""
    
    @staticmethod
    def log_upload(filename: str, size_bytes: int, mime_type: str, memory_id: str, user_id: str):
        logger.info(
            f"[UPLOAD] memory_id={memory_id} filename='{filename}' "
            f"size={size_bytes}B mime='{mime_type}' user={user_id}"
        )

    @staticmethod
    def log_embedding(memory_id: str, chunk_count: int, duration_ms: float):
        logger.info(
            f"[EMBEDDING] memory_id={memory_id} chunks={chunk_count} "
            f"duration={duration_ms:.2f}ms ({duration_ms/max(1, chunk_count):.2f}ms/chunk)"
        )

    @staticmethod
    def log_search(workspace_id: str, query_len: int, results_count: int, duration_ms: float, hybrid_boosted: int = 0):
        logger.info(
            f"[SEARCH] workspace_id={workspace_id} query_len={query_len} "
            f"results={results_count} hybrid_boosted={hybrid_boosted} duration={duration_ms:.2f}ms"
        )

    @staticmethod
    def log_ai_generation(model: str, prompt_chars: int, answer_chars: int, duration_ms: float):
        logger.info(
            f"[AI_GENERATION] model={model} prompt_chars={prompt_chars} "
            f"answer_chars={answer_chars} duration={duration_ms:.2f}ms"
        )

    @staticmethod
    def log_error(context: str, error: Exception, extra: Optional[Dict[str, Any]] = None):
        logger.error(
            f"[ERROR] {context}: {str(error)} | extra={extra or {}}",
            exc_info=True
        )

@contextmanager
def log_timing(operation_name: str, **kwargs):
    """Context manager to measure and log execution latency."""
    start = time.perf_counter()
    try:
        yield
    finally:
        duration_ms = (time.perf_counter() - start) * 1000.0
        logger.info(f"[TIMING] {operation_name} completed in {duration_ms:.2f}ms | {kwargs}")
