from unittest.mock import Mock, patch
from fastapi.testclient import TestClient


@patch("app.services.ai.groq_provider.GroqProvider.generate")
@patch("app.services.conversation_service.ContextAnswerService.retrieve_context")
def test_search_conversations_api(mock_retrieve, mock_gen_result, auth_client: TestClient, test_workspace):
    mock_retrieve.return_value = {"context": "Context", "sources": [{"memory_id": "00000000-0000-0000-0000-000000000001", "title": "Doc", "score": 0.9}]}
    from app.services.ai.schemas import AIResponse
    mock_gen_result.return_value = AIResponse(content="Python is a programming language.", model="llama-3.3-70b-versatile", provider="groq")

    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Python Discussion"})
    conv_id = create_resp.json()["id"]

    auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages",
        json={"message": "Tell me about Python"},
    )

    # Search by query
    search_resp = auth_client.get(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/search?q=Python"
    )
    assert search_resp.status_code == 200
    data = search_resp.json()
    assert data["total"] >= 1
    assert data["items"][0]["conversation_id"] == conv_id
    assert "Python" in data["items"][0]["matching_message_preview"]
