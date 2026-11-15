from unittest.mock import Mock, patch
from fastapi.testclient import TestClient


@patch("app.services.ai.groq_provider.GroqProvider.generate")
@patch("app.services.conversation_service.ContextAnswerService.retrieve_context")
def test_chat_analytics_api(mock_retrieve, mock_gen_result, auth_client: TestClient, test_workspace):
    mock_retrieve.return_value = {"context": "Context", "sources": [{"memory_id": "00000000-0000-0000-0000-000000000001", "title": "Doc", "score": 0.9}]}
    from app.services.ai.schemas import AIResponse
    mock_gen_result.return_value = AIResponse(content="Analytics answer.", model="llama-3.3-70b-versatile", provider="groq")

    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Analytics Chat"})
    conv_id = create_resp.json()["id"]

    auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages",
        json={"message": "Test message"},
    )

    resp = auth_client.get(f"/api/v1/workspaces/{test_workspace.id}/analytics/chat")
    assert resp.status_code == 200
    data = resp.json()
    assert data["conversation_count"] >= 1
    assert data["message_count"] >= 2
    assert data["user_message_count"] >= 1
    assert data["assistant_message_count"] >= 1
    assert data["average_generation_time_ms"] >= 0
