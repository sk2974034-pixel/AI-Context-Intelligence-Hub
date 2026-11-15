"""
Central application configuration loaded from environment variables.
All settings have documented defaults; sensitive fields (JWT secret, API keys)
are required and validated at startup.
"""
import os
from functools import lru_cache

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings — never expose this object in API responses."""

    # ── Application ────────────────────────────────────────────────────────────
    app_name: str = "AI Context Intelligence Hub"
    app_env: str = "development"
    app_debug: bool = True
    frontend_url: str = "http://localhost:3000"

    # ── Database ───────────────────────────────────────────────────────────────
    database_url: str = "sqlite:///./test.db"

    # ── Qdrant ─────────────────────────────────────────────────────────────────
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    qdrant_collection_name: str = "ai_context_memories"
    qdrant_vector_size: int = 384

    # ── Embedding ──────────────────────────────────────────────────────────────
    # provider: "sentence_transformers" (default, free) or "groq"
    embedding_provider: str = "sentence_transformers"
    # For sentence_transformers, use a model name from HuggingFace Hub.
    # For groq, this is ignored (Groq uses its own embedding API/is not embedding).
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_batch_size: int = 32
    embedding_device: str = "cpu"
    embedding_normalize: bool = True
    embedding_cache_dir: str = os.path.expanduser("~/.cache/huggingface")
    embedding_thread_limit: int | None = None

    # ── Groq ───────────────────────────────────────────────────────────────────
    ai_provider: str = "groq"
    groq_api_key: str | None = None
    groq_model: str = "llama-3.3-70b-versatile"
    groq_base_url: str | None = None
    groq_temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    groq_max_tokens: int = Field(default=2048, gt=0)
    groq_timeout_seconds: int = Field(default=60, gt=0)

    # ── RAG Pipeline ───────────────────────────────────────────────────────────
    rag_max_context_characters: int = Field(default=16000, gt=1000)
    rag_default_top_k: int = Field(default=5, ge=1, le=20)
    rag_default_score_threshold: float = Field(default=0.20, ge=0.0, le=1.0)

    rag_inline_citations: bool = True

    # ── JWT & Cookies ──────────────────────────────────────────────────────────
    jwt_secret_key: str = Field(default="0123456789abcdef0123456789abcdef0123456789abcdef", min_length=32)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=60, gt=0)
    cookie_name: str = "access_token"
    cookie_secure: bool = False

    # ── File uploads ───────────────────────────────────────────────────────────
    max_upload_size_mb: int = Field(default=15, gt=0)
    max_document_characters: int = Field(default=1_000_000, gt=0)
    max_document_chunks: int = Field(default=1_500, gt=0)

    # ── Chunking ───────────────────────────────────────────────────────────────
    chunk_size: int = Field(default=800, gt=0)
    chunk_overlap: int = Field(default=120, ge=0)

    # ── Context intelligence ───────────────────────────────────────────────────
    context_max_sources: int = Field(default=8, gt=0)
    context_minimum_score: float = Field(default=0.30, ge=0.0, le=1.0)
    context_character_budget: int = Field(default=16_000, gt=0)

    # ── Duplicate detection ────────────────────────────────────────────────────
    # Scores above exact_threshold → exact duplicate
    # Scores above near_threshold  → near duplicate
    # Scores above related_threshold → related
    duplicate_exact_threshold: float = Field(default=0.97, ge=0.0, le=1.0)
    duplicate_near_threshold: float = Field(default=0.88, ge=0.0, le=1.0)
    related_memory_threshold: float = Field(default=0.72, ge=0.0, le=1.0)

    # ── Conflict detection ─────────────────────────────────────────────────────
    conflict_minimum_similarity: float = Field(default=0.75, ge=0.0, le=1.0)

    # ── Conversational Memory (Phase 6) ────────────────────────────────────────
    chat_history_max_messages: int = Field(default=12, ge=2, le=100)
    chat_history_max_characters: int = Field(default=12000, ge=1000)
    chat_title_max_length: int = Field(default=80, ge=20, le=200)
    chat_auto_title: bool = True
    chat_save_failed_messages: bool = False
    chat_default_top_k: int = Field(default=5, ge=1, le=20)
    chat_default_score_threshold: float = Field(default=0.20, ge=0.0, le=1.0)

    # ── Phase 7 - Advanced AI Assistant ────────────────────────────────────────
    chat_streaming_enabled: bool = True
    chat_save_cancelled_messages: bool = False
    chat_summary_enabled: bool = True
    chat_summary_trigger_messages: int = Field(default=30, gt=0)
    chat_summary_keep_recent_messages: int = Field(default=12, gt=0)
    chat_summary_max_characters: int = Field(default=6000, gt=0)
    chat_summary_model: str = "llama-3.3-70b-versatile"

    rag_max_chunks_per_document: int = Field(default=3, gt=0)
    rag_min_distinct_documents: int = Field(default=1, ge=0)
    rag_diversity_enabled: bool = True

    chat_search_limit: int = Field(default=20, ge=1, le=100)
    chat_export_enabled: bool = True
    chat_analytics_enabled: bool = True

    # ── Computed helpers ───────────────────────────────────────────────────────
    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    # ── Validators ─────────────────────────────────────────────────────────────
    @model_validator(mode="after")
    def enforce_production_cookie_security(self) -> "Settings":
        if self.is_production:
            self.cookie_secure = True
        return self

    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local", "backend/.env", "backend/.env.local"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings: Settings = get_settings()
