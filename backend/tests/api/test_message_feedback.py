from unittest.mock import Mock, patch
from fastapi.testclient import TestClient


@patch("app.services.ai.groq_provider.GroqProvider.generate")
@patch("app.services.conversation_service.ContextAnswerService.retrieve_context")
def test_submit_message_feedback(mock_retrieve, mock_gen_result, auth_client: TestClient, test_workspace):
    mock_retrieve.return_value = {"context": "Context", "sources": [{"memory_id": "00000000-0000-0000-0000-000000000001", "title": "Doc", "score": 0.9}]}
    from app.services.ai.schemas import AIResponse
    mock_gen_result.return_value = AIResponse(content="Answer", model="llama-3.3-70b-versatile", provider="groq")

    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Feedback Chat"})
    conv_id = create_resp.json()["id"]

    msg_resp = auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages",
        json={"message": "Question"},
    )
    asst_msg_id = msg_resp.json()["assistant_message_id"]

    # Submit HELPFUL feedback
    fb_resp1 = auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages/{asst_msg_id}/feedback",
        json={"value": "helpful", "comment": "Great answer!"},
    )
    assert fb_resp1.status_code == 200
    assert fb_resp1.json()["value"] == "helpful"
    assert fb_resp1.json()["comment"] == "Great answer!"

    # Update to NOT_HELPFUL
    fb_resp2 = auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages/{asst_msg_id}/feedback",
        json={"value": "not_helpful", "comment": "Actually inaccurate"},
    )
    assert fb_resp2.status_code == 200
    assert fb_resp2.json()["value"] == "not_helpful"
    assert fb_resp2.json()["comment"] == "Actually inaccurate"
