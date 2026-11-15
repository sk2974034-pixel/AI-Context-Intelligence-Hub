from unittest.mock import Mock, patch
from fastapi.testclient import TestClient


@patch("app.services.ai.groq_provider.GroqProvider.generate")
@patch("app.services.conversation_service.ContextAnswerService.retrieve_context")
def test_regenerate_message_api(mock_retrieve, mock_gen_result, auth_client: TestClient, test_workspace):
    mock_retrieve.return_value = {"context": "Context", "sources": [{"memory_id": "00000000-0000-0000-0000-000000000001", "title": "Doc", "score": 0.9}]}
    from app.services.ai.schemas import AIResponse
    mock_gen_result.return_value = AIResponse(content="Initial answer.", model="llama-3.3-70b-versatile", provider="groq")

    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Regen Chat"})
    conv_id = create_resp.json()["id"]

    msg_resp = auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages",
        json={"message": "Original question"},
    )
    asst_msg_id = msg_resp.json()["assistant_message_id"]
    assert msg_resp.json()["answer"] == "Initial answer."

    # Change gemini response for regeneration
    from app.services.ai.schemas import AIResponse
    mock_gen_result.return_value = AIResponse(content="Regenerated better answer.", model="llama-3.3-70b-versatile", provider="groq")

    regen_resp = auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages/{asst_msg_id}/regenerate",
        json={},
    )
    assert regen_resp.status_code == 201
    assert regen_resp.json()["answer"] == "Regenerated better answer."
    assert regen_resp.json()["question"] == "Original question"

    # Verify old message is marked as replaced
    list_resp = auth_client.get(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages")
    msgs = list_resp.json()
    old_msg = next(m for m in msgs if m["id"] == asst_msg_id)
    assert old_msg["error_code"] == "REPLACED"
    new_msg = next(m for m in msgs if m["id"] == regen_resp.json()["assistant_message_id"])
    assert new_msg["replaces_message_id"] == asst_msg_id
