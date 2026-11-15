from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.message_feedback import MessageFeedbackValue


class FeedbackRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    value: MessageFeedbackValue = Field(..., description="Feedback rating value: helpful or not_helpful")
    comment: Optional[str] = Field(default=None, max_length=1000, description="Optional user comment explaining feedback")


class FeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    message_id: UUID
    user_id: UUID
    value: MessageFeedbackValue
    comment: Optional[str] = None
    created_at: datetime
    updated_at: datetime
