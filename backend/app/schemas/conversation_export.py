import enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ConversationExportFormat(str, enum.Enum):
    MARKDOWN = "markdown"
    TXT = "txt"
    JSON = "json"


class ExportMessageItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    role: str
    content: str
    created_at: str
    sources: Optional[List[Dict[str, Any]]] = None
    model: Optional[str] = None
    generation_time_ms: Optional[float] = None


class ConversationExportData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    conversation_id: UUID
    title: str
    workspace_name: str
    exported_at: str
    messages: List[ExportMessageItem]
