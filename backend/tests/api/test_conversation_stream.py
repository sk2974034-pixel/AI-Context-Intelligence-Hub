import uuid
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient


@patch("app.services.streaming_chat_service.StreamingChatService.stream_message")
def test_stream_message_endpoint(mock_stream, auth_client: TestClient, test_workspace):
    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Stream Chat"})
    conv_id = create_resp.json()["id"]

    async def fake_stream(*args, **kwargs):
        yield 'data: {"type": "metadata", "conversation_id": "' + conv_id + '"}\n\n'
        yield 'data: {"type": "sources", "sources": []}\n\n'
        yield 'data: {"type": "token", "content": "Hello world"}\n\n'
        yield 'data: {"type": "done", "assistant_message_id": "' + str(uuid.uuid4()) + '"}\n\n'
        yield 'data: {"type": "close"}\n\n'

    mock_stream.side_effect = fake_stream

    resp = auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages/stream",
        json={"message": "Say hello"},
    )
    assert resp.status_code == 200
    assert "text/event-stream" in resp.headers["content-type"]
    assert 'data: {"type": "metadata"' in resp.text
    assert 'data: {"type": "token", "content": "Hello world"}' in resp.text
    assert 'data: {"type": "close"}' in resp.text
