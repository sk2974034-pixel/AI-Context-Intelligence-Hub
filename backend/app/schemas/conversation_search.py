from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ConversationSearchItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    conversation_id: UUID
    title: str
    matching_message_preview: str
    matched_role: str
    updated_at: datetime
    rank: float


class ConversationSearchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    items: List[ConversationSearchItem]
    total: int
    query: str
