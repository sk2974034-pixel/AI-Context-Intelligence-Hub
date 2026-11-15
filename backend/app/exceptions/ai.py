"""
Generic exceptions for AI Providers.
These replace Gemini-specific exceptions and should be used throughout the application.
"""

class AIProviderError(Exception):
    """Base class for all AI provider errors."""
    pass

class AIRateLimitError(AIProviderError):
    """Raised when the AI provider rate limit or quota is exceeded."""
    pass

class AIAuthenticationError(AIProviderError):
    """Raised when the AI provider API key or authentication is invalid."""
    pass

class AITimeoutError(AIProviderError):
    """Raised when the AI provider request times out."""
    pass

class AIConnectionError(AIProviderError):
    """Raised when there is a network connection error to the AI provider."""
    pass

class AIUnavailableError(AIProviderError):
    """Raised when the AI provider service is temporarily unavailable (e.g. 503 or 500)."""
    pass

class AIInvalidRequestError(AIProviderError):
    """Raised when the AI provider rejects the request as invalid (e.g. 400)."""
    pass

class AIEmptyResponseError(AIProviderError):
    """Raised when the AI provider returns an empty response."""
    pass

class AIContentFilterError(AIProviderError):
    """Raised when the AI provider blocks the content due to safety filters."""
    pass

class AIConfigurationError(AIProviderError):
    """Raised when the AI provider is not properly configured."""
    pass

class AIGenerationError(AIProviderError):
    """Raised when the AI provider fails to generate a response."""
    pass
