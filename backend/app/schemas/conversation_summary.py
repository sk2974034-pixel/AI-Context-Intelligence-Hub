from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ConversationSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    conversation_id: UUID
    summary: str
    covered_until_message_id: Optional[UUID] = None
    covered_message_count: int
    model: Optional[str] = None
    created_at: datetime
    updated_at: datetime
