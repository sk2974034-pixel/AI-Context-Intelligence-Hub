import json
from dataclasses import dataclass
from typing import Literal, Optional, TypedDict


class AIMessage(TypedDict):
    """A generic message for chat completion."""
    role: Literal["system", "user", "assistant"]
    content: str


@dataclass
class AIResponse:
    """A generic non-streaming AI response."""
    content: str
    model: str
    provider: str
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None


@dataclass
class AIStreamChunk:
    """A generic chunk for streaming AI responses."""
    text: str
    finish_reason: Optional[str] = None
