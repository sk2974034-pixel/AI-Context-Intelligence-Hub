from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TopDocumentStat(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    memory_id: UUID
    title: str
    citation_count: int


class ChatAnalyticsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    conversation_count: int
    message_count: int
    user_message_count: int
    assistant_message_count: int
    average_generation_time_ms: float
    context_used_rate: float
    no_context_rate: float
    average_source_count: float
    helpful_feedback_count: int
    not_helpful_feedback_count: int
    top_documents: List[TopDocumentStat] = Field(default_factory=list)
