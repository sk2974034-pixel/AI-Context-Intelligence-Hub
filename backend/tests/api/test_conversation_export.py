from unittest.mock import Mock, patch
from fastapi.testclient import TestClient


@patch("app.services.ai.groq_provider.GroqProvider.generate")
@patch("app.services.conversation_service.ContextAnswerService.retrieve_context")
def test_export_conversation_api(mock_retrieve, mock_gen_result, auth_client: TestClient, test_workspace):
    mock_retrieve.return_value = {"context": "Context", "sources": []}
    from app.services.ai.schemas import AIResponse
    mock_gen_result.return_value = AIResponse(content="Exported answer.", model="llama-3.3-70b-versatile", provider="groq")

    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Export Chat API"})
    conv_id = create_resp.json()["id"]

    auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages",
        json={"message": "Export this"},
    )

    # Markdown
    md_resp = auth_client.get(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/export?format=markdown")
    assert md_resp.status_code == 200
    assert "text/markdown" in md_resp.headers["content-type"]
    assert "attachment; filename=" in md_resp.headers["content-disposition"]
    assert "# Export Chat API" in md_resp.text

    # JSON
    json_resp = auth_client.get(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/export?format=json")
    assert json_resp.status_code == 200
    assert "application/json" in json_resp.headers["content-type"]
    assert "Export Chat API" in json_resp.text

    # TXT
    txt_resp = auth_client.get(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/export?format=txt")
    assert txt_resp.status_code == 200
    assert "text/plain" in txt_resp.headers["content-type"]
    assert "CONVERSATION: Export Chat API" in txt_resp.text
