import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.ai.groq_provider import GroqProvider
from app.services.ai.schemas import AIMessage
from app.exceptions.ai import AIEmptyResponseError

@pytest.fixture
def mock_settings():
    settings = MagicMock()
    settings.groq_api_key = "test_key"
    settings.groq_base_url = "https://api.groq.com/openai/v1"
    settings.groq_model = "llama-3.3-70b-versatile"
    settings.groq_temperature = 0.2
    settings.groq_max_tokens = 2048
    settings.groq_timeout_seconds = 60
    return settings

@pytest.mark.asyncio
async def test_generate_success(mock_settings):
    provider = GroqProvider(mock_settings)
    
    with patch.object(provider.client.chat.completions, 'create', new_callable=AsyncMock) as mock_create:
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Hello there"
        mock_response.usage.prompt_tokens = 10
        mock_response.usage.completion_tokens = 10
        mock_response.usage.total_tokens = 20
        mock_create.return_value = mock_response

        messages = [{"role": "user", "content": "Hi"}]
        response = await provider.generate(messages)
        
        assert response.content == "Hello there"
        assert response.model == "llama-3.3-70b-versatile"
        assert response.provider == "groq"
        assert response.total_tokens == 20
