"""
Backward-compatible wrapper for AI settings.
Redirects to central Settings in app.core.config.
"""
from app.core.config import settings

class AISettings:
    @property
    def QDRANT_URL(self) -> str:
        return settings.qdrant_url

    @property
    def QDRANT_API_KEY(self) -> str:
        return settings.qdrant_api_key

    @property
    def EMBEDDING_MODEL_NAME(self) -> str:
        return settings.embedding_model

    @property
    def EMBEDDING_BATCH_SIZE(self) -> int:
        return settings.embedding_batch_size

    @property
    def CHUNK_SIZE(self) -> int:
        return settings.chunk_size

    @property
    def CHUNK_OVERLAP(self) -> int:
        return settings.chunk_overlap

    @property
    def QDRANT_COLLECTION_NAME(self) -> str:
        return settings.qdrant_collection_name

    @property
    def QDRANT_VECTOR_SIZE(self) -> int:
        return settings.qdrant_vector_size

ai_settings = AISettings()
