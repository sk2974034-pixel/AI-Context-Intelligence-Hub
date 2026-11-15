from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient

def test_ai_health_check_configured(client: TestClient):
    with patch("app.api.ai_health.get_ai_provider") as mock_get_provider:
        mock_provider = AsyncMock()
        mock_provider.health_check.return_value = {"status": "available", "provider": "groq", "model": "llama-3.3-70b-versatile"}
        mock_get_provider.return_value = mock_provider
        
        response = client.get("/api/v1/health/ai")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "available"
        assert data["provider"] == "groq"
        assert "model" in data

def test_ai_health_check_unconfigured(client: TestClient):
    with patch("app.api.ai_health.get_ai_provider") as mock_get_provider:
        mock_provider = AsyncMock()
        mock_provider.health_check.return_value = {"status": "unavailable", "provider": "groq", "error_code": "AI_CONFIGURATION_ERROR"}
        mock_get_provider.return_value = mock_provider
        
        response = client.get("/api/v1/health/ai")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "unavailable"
        assert data["error_code"] == "AI_CONFIGURATION_ERROR"
