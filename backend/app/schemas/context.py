from typing import List, Optional, Union
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ContextQuestionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=2, max_length=4000)
    top_k: int = Field(default=5, ge=1, le=20)
    score_threshold: float = Field(default=0.2, ge=0.0, le=1.0)

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, v: str) -> str:
        stripped = v.strip()
        if len(stripped) < 2:
            raise ValueError("Question must be at least 2 characters long after trimming whitespace.")
        return stripped


class ContextSource(BaseModel):
    memory_id: Union[UUID, str]
    title: str
    chunk_id: Union[UUID, str]
    score: float
    content: str


class ContextQuestionResponse(BaseModel):
    question: str
    answer: str
    context_used: bool
    sources: List[ContextSource]
    model: Optional[str] = None
    source_count: int
    generation_time_ms: Optional[float] = None
