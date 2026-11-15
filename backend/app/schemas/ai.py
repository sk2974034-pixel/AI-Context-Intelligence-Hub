from datetime import datetime
import uuid
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, model_validator

class FileUploadResponse(BaseModel):
    memory_id: uuid.UUID
    filename: str
    content_type: str
    size_bytes: int
    chunks_created: int = 0
    chunk_count: int = 0
    embedding_status: str = "pending"
    message: str = "File uploaded and processed successfully"

    @model_validator(mode="after")
    def sync_chunk_counts(self) -> "FileUploadResponse":
        if self.chunks_created == 0 and self.chunk_count > 0:
            self.chunks_created = self.chunk_count
        elif self.chunk_count == 0 and self.chunks_created > 0:
            self.chunk_count = self.chunks_created
        return self

# Alias for backward compatibility with upload.py
UploadResponse = FileUploadResponse

class TextUploadRequest(BaseModel):
    title: str = Field(..., min_length=1)
    content: Optional[str] = None
    text: Optional[str] = None
    source: str = "manual"
    tags: Optional[List[str]] = Field(default_factory=list)
    metadata_: Optional[Dict[str, Any]] = Field(default_factory=dict, alias="metadata")

    @model_validator(mode="before")
    @classmethod
    def ensure_text_or_content(cls, values: Any) -> Any:
        if isinstance(values, dict):
            content = values.get("content")
            text = values.get("text")
            if not content and not text:
                raise ValueError("Either 'content' or 'text' must be provided.")
            if not content and text:
                values["content"] = text
            elif not text and content:
                values["text"] = content
        return values

class ChunkResponse(BaseModel):
    id: uuid.UUID
    memory_id: uuid.UUID
    workspace_id: Optional[uuid.UUID] = None
    chunk_index: int
    content: str
    metadata_: Dict[str, Any] = Field(default_factory=dict, alias="metadata")
    created_at: Optional[datetime] = None

    @model_validator(mode="before")
    @classmethod
    def extract_metadata_from_orm(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            val = getattr(data, "metadata_", {})
            return {
                "id": data.id,
                "memory_id": data.memory_id,
                "workspace_id": getattr(data, "workspace_id", None),
                "chunk_index": data.chunk_index,
                "content": data.content,
                "metadata": val,
                "created_at": getattr(data, "created_at", None),
                "vector_id": getattr(data, "vector_id", None),
                "vector_dimensions": getattr(data, "vector_dimensions", None),
            }
        return data

    model_config = {"from_attributes": True, "populate_by_name": True}

class ChunkDetailResponse(ChunkResponse):
    vector_id: str
    vector_dimensions: Optional[int] = None

class SearchResultChunk(BaseModel):
    chunk_id: uuid.UUID
    memory_id: uuid.UUID
    content: str
    score: float
    metadata_: Dict[str, Any] = Field(default_factory=dict, alias="metadata")
    highlighted_text: Optional[str] = None

class SearchMemoryResult(BaseModel):
    memory_id: uuid.UUID
    title: str
    source: str
    best_score: float
    matched_chunks: List[SearchResultChunk]

class SemanticSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    limit: int = Field(default=5, ge=1, le=50)
    similarity_threshold: float = Field(default=0.3, ge=0.0, le=1.0)
    tags: Optional[List[str]] = None
    memory_id: Optional[uuid.UUID] = None
    hybrid: bool = False

class RebuildEmbeddingsResponse(BaseModel):
    message: str
    queued_count: int
    memory_ids: List[uuid.UUID]
