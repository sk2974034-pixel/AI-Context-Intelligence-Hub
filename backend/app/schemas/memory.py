
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class MemoryCreate(BaseModel):
    title: str = Field(
        ...,
        min_length=1,
        description="Title of the memory",
    )

    content: str = Field(
        ...,
        min_length=1,
        description="Content of the memory",
    )

    memory_type: str = Field(
        default="text",
        description="Type of the memory (e.g., text, document)",
    )

    source: str = Field(
        default="manual",
        description="Source of the memory",
    )

    tags: Optional[List[str]] = Field(
        default_factory=list,
        description="List of tags",
    )

    metadata_: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        alias="metadata",
        description="Additional metadata",
    )


class MemoryUpdate(BaseModel):
    title: Optional[str] = Field(
        None,
        min_length=1,
    )

    content: Optional[str] = Field(
        None,
        min_length=1,
    )

    memory_type: Optional[str] = None

    source: Optional[str] = None

    tags: Optional[List[str]] = None

    metadata_: Optional[Dict[str, Any]] = Field(
        None,
        alias="metadata",
    )

    is_archived: Optional[bool] = None


class MemoryResponse(BaseModel):
    id: uuid.UUID
    workspace_id: uuid.UUID
    title: str
    content: str
    memory_type: str
    source: str
    tags: List[str]

    # Embedding processing status
    embedding_status: str = "pending"
    file_path: Optional[str] = None

    # Read metadata_ from SQLAlchemy and expose it as "metadata".
    metadata_: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        serialization_alias="metadata",
    )

    is_archived: bool
    created_by: Optional[uuid.UUID] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )


class MemoryListResponse(BaseModel):
    items: List[MemoryResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class MemorySearchRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
    )

    limit: int = Field(
        default=10,
        ge=1,
        le=100,
    )

    memory_type: Optional[str] = None

    tags: Optional[List[str]] = None


class ChunkMatch(BaseModel):
    chunk_id: uuid.UUID
    content: str
    similarity: float
    highlighted_text: Optional[str] = None


class SemanticSearchResponse(BaseModel):
    memory: MemoryResponse
    similarity: float
    matches: List[ChunkMatch]
