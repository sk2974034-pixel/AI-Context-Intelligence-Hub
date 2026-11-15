from datetime import datetime
from typing import Any, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.config import settings
from app.models.enums import ConversationRole


class ConversationCreateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: Optional[str] = Field(default=None, max_length=200)

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            stripped = v.strip()
            return stripped if stripped else None
        return v


class ConversationUpdateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Title must not be blank after trimming whitespace.")
        return stripped


class ConversationSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    workspace_id: UUID
    created_by: UUID
    title: str
    created_at: datetime
    updated_at: datetime
    last_message_at: Optional[datetime] = None
    message_count: int = 0


class ConversationMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    conversation_id: UUID
    role: ConversationRole
    content: str
    sources: Optional[List[dict[str, Any]]] = None
    model: Optional[str] = None
    context_used: bool
    generation_time_ms: Optional[float] = None
    created_at: datetime
    replaces_message_id: Optional[UUID] = None
    error_code: Optional[str] = None


class ConversationRegenerateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: Optional[str] = Field(default=None, max_length=4000)
    top_k: int = Field(default_factory=lambda: getattr(settings, "chat_default_top_k", 5), ge=1, le=20)
    score_threshold: float = Field(default_factory=lambda: getattr(settings, "chat_default_score_threshold", 0.20), ge=0.0, le=1.0)


class ConversationDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    workspace_id: UUID
    created_by: UUID
    title: str
    created_at: datetime
    updated_at: datetime
    last_message_at: Optional[datetime] = None
    messages: List[ConversationMessageResponse] = []


class ConversationMessageRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=1, max_length=4000)
    top_k: int = Field(default_factory=lambda: getattr(settings, "chat_default_top_k", 5), ge=1, le=20)
    score_threshold: float = Field(default_factory=lambda: getattr(settings, "chat_default_score_threshold", 0.20), ge=0.0, le=1.0)
    client_message_id: Optional[UUID] = None

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Message must not be blank after trimming whitespace.")
        return stripped


class ConversationMessageResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    conversation_id: UUID
    user_message_id: UUID
    assistant_message_id: UUID
    question: str
    answer: str
    context_used: bool
    model: Optional[str] = None
    source_count: int = 0
    sources: List[dict[str, Any]] = []
    generation_time_ms: float = 0.0
    created_at: datetime


class ConversationListResponse(BaseModel):
    items: List[ConversationSummaryResponse]
    total: int
    limit: int
    offset: int
