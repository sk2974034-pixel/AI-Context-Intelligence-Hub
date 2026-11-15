from app.core.config import Settings
from app.services.ai.base import AIProvider
from app.services.ai.groq_provider import GroqProvider

def get_ai_provider(settings: Settings) -> AIProvider:
    """Factory to get the configured AI Provider."""
    if settings.ai_provider.lower() == "groq":
        return GroqProvider(settings)
    
    raise ValueError(f"Unsupported AI provider: {settings.ai_provider}")
