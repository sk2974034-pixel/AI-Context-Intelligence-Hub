import uuid
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from app.exceptions.ai import (
    AIConfigurationError,
    AIRateLimitError,
    AITimeoutError,
    AIGenerationError,
)


def test_create_conversation_api(auth_client: TestClient, test_workspace):
    resp = auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/conversations",
        json={"title": "My New Chat"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "My New Chat"
    assert data["workspace_id"] == str(test_workspace.id)


def test_list_conversations_api(auth_client: TestClient, test_workspace):
    auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Chat 1"})
    auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Chat 2"})
    
    resp = auth_client.get(f"/api/v1/workspaces/{test_workspace.id}/conversations")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 2
    assert len(data["items"]) >= 2


def test_rename_conversation_api(auth_client: TestClient, test_workspace):
    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Old Title"})
    conv_id = create_resp.json()["id"]
    
    patch_resp = auth_client.patch(
        f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}",
        json={"title": "Renamed Chat"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["title"] == "Renamed Chat"


def test_delete_conversation_api(auth_client: TestClient, test_workspace):
    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "To Delete"})
    conv_id = create_resp.json()["id"]
    
    del_resp = auth_client.delete(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}")
    assert del_resp.status_code == 204
    
    get_resp = auth_client.get(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}")
    assert get_resp.status_code == 404


def test_send_message_success_api(auth_client: TestClient, test_workspace):
    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Chat"})
    conv_id = create_resp.json()["id"]
    
    mock_retrieval = {
        "context": "Context doc.",
        "sources": [{"memory_id": str(uuid.uuid4()), "title": "Doc", "chunk_id": str(uuid.uuid4()), "score": 0.9, "content": "Context doc."}]
    }
    from app.services.ai.schemas import AIResponse
    mock_gen_result = AIResponse(content="Grounded response.", model="llama-3.3-70b-versatile", provider="groq")
    
    with patch("app.services.context_answer_service.ContextAnswerService.retrieve_context", return_value=mock_retrieval), \
         patch("app.services.ai.groq_provider.GroqProvider.generate", return_value=mock_gen_result):
         
        msg_resp = auth_client.post(
            f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages",
            json={"message": "Hello AI"},
        )
        assert msg_resp.status_code == 201
        data = msg_resp.json()
        assert data["question"] == "Hello AI"
        assert data["answer"] == "Grounded response."
        assert data["context_used"] is True
        assert data["source_count"] == 1


def test_send_message_empty_context_api(auth_client: TestClient, test_workspace):
    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Chat"})
    conv_id = create_resp.json()["id"]
    
    with patch("app.services.context_answer_service.ContextAnswerService.retrieve_context", return_value={"context": "", "sources": []}):
        msg_resp = auth_client.post(
            f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages",
            json={"message": "Unknown topic"},
        )
        assert msg_resp.status_code == 201
        data = msg_resp.json()
        assert data["context_used"] is False
        assert "I could not find enough information" in data["answer"]
        assert data["source_count"] == 0


def test_send_message_idempotency_api(auth_client: TestClient, test_workspace):
    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Chat"})
    conv_id = create_resp.json()["id"]
    client_id = str(uuid.uuid4())
    
    mock_retrieval = {
        "context": "Context doc.",
        "sources": [{"memory_id": str(uuid.uuid4()), "title": "Doc", "chunk_id": str(uuid.uuid4()), "score": 0.9, "content": "Context doc."}]
    }
    from app.services.ai.schemas import AIResponse
    mock_gen_result = AIResponse(content="Idempotent response.", model="llama-3.3-70b-versatile", provider="groq")
    
    with patch("app.services.context_answer_service.ContextAnswerService.retrieve_context", return_value=mock_retrieval), \
         patch("app.services.ai.groq_provider.GroqProvider.generate", return_value=mock_gen_result) as mock_gen:
         
        resp1 = auth_client.post(
            f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages",
            json={"message": "Repeat question", "client_message_id": client_id},
        )
        assert resp1.status_code == 201
        
        resp2 = auth_client.post(
            f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages",
            json={"message": "Repeat question", "client_message_id": client_id},
        )
        assert resp2.status_code == 201
        assert resp1.json()["assistant_message_id"] == resp2.json()["assistant_message_id"]
        assert mock_gen.call_count == 1


def test_unauthenticated_access_api(client: TestClient, test_workspace):
    resp = client.get(f"/api/v1/workspaces/{test_workspace.id}/conversations")
    assert resp.status_code == 401


from app.models.workspace import Workspace

def test_unauthorized_workspace_access_api(auth_client: TestClient, db_session):
    other_ws = Workspace(
        id=uuid.uuid4(),
        name="Other Workspace",
        owner_id=uuid.uuid4(),
    )
    db_session.add(other_ws)
    db_session.commit()
    
    resp = auth_client.get(f"/api/v1/workspaces/{other_ws.id}/conversations")
    assert resp.status_code == 403


def test_conversation_in_another_workspace_api(auth_client: TestClient, test_workspace):
    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Chat"})
    conv_id = create_resp.json()["id"]
    
    other_ws_id = uuid.uuid4()
    resp = auth_client.get(f"/api/v1/workspaces/{other_ws_id}/conversations/{conv_id}")
    assert resp.status_code == 404


def test_gemini_exception_mappings_api(auth_client: TestClient, test_workspace):
    create_resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations", json={"title": "Chat"})
    conv_id = create_resp.json()["id"]
    
    mock_retrieval = {
        "context": "Context doc.",
        "sources": [{"memory_id": str(uuid.uuid4()), "title": "Doc", "chunk_id": str(uuid.uuid4()), "score": 0.9, "content": "Context doc."}]
    }
    
    with patch("app.services.context_answer_service.ContextAnswerService.retrieve_context", return_value=mock_retrieval):
        # 503
        with patch("app.services.ai.groq_provider.GroqProvider.generate", side_effect=AIConfigurationError("Err")):
            resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages", json={"message": "Q"})
            assert resp.status_code == 503
            
        # 429
        with patch("app.services.ai.groq_provider.GroqProvider.generate", side_effect=AIRateLimitError("Err")):
            resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages", json={"message": "Q"})
            assert resp.status_code == 429
            
        # 504
        with patch("app.services.ai.groq_provider.GroqProvider.generate", side_effect=AITimeoutError("Err")):
            resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages", json={"message": "Q"})
            assert resp.status_code == 504
            
        # 502
        with patch("app.services.ai.groq_provider.GroqProvider.generate", side_effect=AIGenerationError("Err")):
            resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/conversations/{conv_id}/messages", json={"message": "Q"})
            assert resp.status_code == 502
