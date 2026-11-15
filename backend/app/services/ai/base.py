from abc import ABC, abstractmethod
from typing import AsyncIterator, Sequence

from app.services.ai.schemas import AIMessage, AIResponse, AIStreamChunk


class AIProvider(ABC):
    """Abstract interface for AI Providers."""

    @abstractmethod
    async def generate(
        self,
        messages: Sequence[AIMessage],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AIResponse:
        """Generate a complete non-streaming response."""
        ...

    @abstractmethod
    async def stream(
        self,
        messages: Sequence[AIMessage],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[AIStreamChunk]:
        """Stream the AI response."""
        ...

    @abstractmethod
    async def health_check(self) -> dict:
        """Check the health and configuration status of the provider."""
        ...
