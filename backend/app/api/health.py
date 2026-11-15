from datetime import UTC, datetime
from typing import Any, Dict

from fastapi import APIRouter

from app.db.session import test_database_connection
from app.services.qdrant_service import test_qdrant_connection
from app.engine.embeddings import EmbeddingEngine

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
async def health() -> Dict[str, Any]:
    db = test_database_connection()
    qdrant = test_qdrant_connection()
    return {
        "status": "healthy",
        "database": "connected" if db else "failed",
        "qdrant": "connected" if qdrant else "failed",
        "embeddings": EmbeddingEngine.get_health(),
        "timestamp": datetime.now(UTC).isoformat(),
    }
