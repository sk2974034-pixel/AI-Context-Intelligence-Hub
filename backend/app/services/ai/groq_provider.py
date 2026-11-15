import json
from typing import AsyncIterator, Sequence

from groq import AsyncGroq
from groq import __version__ as groq_version

import groq

from app.core.config import Settings
from app.core.logging import AILogger
from app.exceptions.ai import (
    AIAuthenticationError,
    AIConnectionError,
    AIEmptyResponseError,
    AIInvalidRequestError,
    AIProviderError,
    AIRateLimitError,
    AITimeoutError,
    AIUnavailableError,
)
from app.services.ai.base import AIProvider
from app.services.ai.schemas import AIMessage, AIResponse, AIStreamChunk


class GroqProvider(AIProvider):
    """Groq API implementation of the AIProvider interface."""

    def __init__(self, settings: Settings):
        if not settings.groq_api_key or not str(settings.groq_api_key).strip():
            raise AIAuthenticationError("Groq API key is not configured.")

        client_kwargs = {
            "api_key": str(settings.groq_api_key),
            "timeout": settings.groq_timeout_seconds,
        }
        if settings.groq_base_url:
            client_kwargs["base_url"] = settings.groq_base_url
            
        self.client = AsyncGroq(**client_kwargs)
        self.model = settings.groq_model
        self.default_temperature = settings.groq_temperature
        self.default_max_tokens = settings.groq_max_tokens

    def _map_exception(self, exc: Exception) -> AIProviderError:
        """Map Groq SDK exceptions to application generic exceptions."""
        if isinstance(exc, groq.RateLimitError):
            return AIRateLimitError(f"Groq API rate limit exceeded: {exc}")
        if isinstance(exc, groq.AuthenticationError):
            return AIAuthenticationError(f"Groq API authentication failed: {exc}")
        if isinstance(exc, groq.APITimeoutError):
            return AITimeoutError(f"Groq API request timed out: {exc}")
        if isinstance(exc, groq.APIConnectionError):
            return AIConnectionError(f"Groq API connection error: {exc}")
        if isinstance(exc, groq.BadRequestError):
            return AIInvalidRequestError(f"Groq API bad request: {exc}")
        if isinstance(exc, groq.InternalServerError):
            return AIUnavailableError(f"Groq API internal server error: {exc}")
        if isinstance(exc, groq.APIStatusError) and exc.status_code >= 500:
            return AIUnavailableError(f"Groq API unavailable (status {exc.status_code}): {exc}")

        return AIProviderError(f"Unexpected Groq API error: {exc}")

    async def generate(
        self,
        messages: Sequence[AIMessage],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AIResponse:
        """Generate a complete non-streaming response."""
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages, # type: ignore
                temperature=temperature if temperature is not None else self.default_temperature,
                max_tokens=max_tokens if max_tokens is not None else self.default_max_tokens,
                stream=False,
            )
        except Exception as exc:
            AILogger.log_error("Groq generation error", exc)
            raise self._map_exception(exc) from exc

        if not response or not response.choices or not response.choices[0].message:
            raise AIEmptyResponseError("Groq returned an empty response.")

        content = response.choices[0].message.content
        if not content:
            raise AIEmptyResponseError("Groq returned a response with no content.")

        usage = response.usage
        prompt_tokens = usage.prompt_tokens if usage else None
        completion_tokens = usage.completion_tokens if usage else None
        total_tokens = usage.total_tokens if usage else None

        return AIResponse(
            content=content,
            model=self.model,
            provider="groq",
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
        )

    async def stream(
        self,
        messages: Sequence[AIMessage],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[AIStreamChunk]:
        """Stream the AI response."""
        try:
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=messages, # type: ignore
                temperature=temperature if temperature is not None else self.default_temperature,
                max_tokens=max_tokens if max_tokens is not None else self.default_max_tokens,
                stream=True,
            )
        except Exception as exc:
            AILogger.log_error("Groq stream error", exc)
            raise self._map_exception(exc) from exc

        has_yielded = False
        try:
            async for chunk in stream:
                if chunk.choices:
                    delta = chunk.choices[0].delta.content
                    finish_reason = chunk.choices[0].finish_reason
                    if delta:
                        has_yielded = True
                        yield AIStreamChunk(text=delta, finish_reason=finish_reason)
                    elif finish_reason:
                        yield AIStreamChunk(text="", finish_reason=finish_reason)
        except Exception as exc:
            AILogger.log_error("Groq streaming chunk error", exc)
            raise self._map_exception(exc) from exc

        if not has_yielded:
            # We don't raise error inside generator if no chunks yielded text, but it's safe to just let it finish.
            pass

    async def health_check(self) -> dict:
        """Check the health and configuration status of the provider."""
        try:
            # A minimal request to verify auth and availability
            await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=1,
            )
            return {
                "status": "available",
                "provider": "groq",
                "model": self.model
            }
        except Exception as exc:
            AILogger.log_error("Groq health check failed", exc)
            err = self._map_exception(exc)
            
            # Extract error code dynamically
            error_code = err.__class__.__name__
            if error_code == "AIAuthenticationError":
                error_code = "AI_CONFIGURATION_ERROR"
            elif error_code == "AIRateLimitError":
                error_code = "AI_RATE_LIMITED"
                
            return {
                "status": "unavailable",
                "provider": "groq",
                "model": self.model,
                "error_code": error_code,
            }
