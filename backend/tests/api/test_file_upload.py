import io
from unittest.mock import patch
from fastapi.testclient import TestClient

@patch("app.services.ai_memory_service.process_memory_embeddings")
def test_upload_text_authenticated(mock_task, auth_client: TestClient, test_workspace):
    response = auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/ai/upload/text",
        json={
            "title": "Test Memory Title",
            "text": "This is a comprehensive test memory content that will be chunked and embedded in the background.",
            "tags": ["test", "ai"],
            "source": "note"
        }
    )
    
    assert response.status_code == 202
    data = response.json()
    assert "memory_id" in data
    assert data["embedding_status"] in ["pending", "processing"]
    assert data["chunk_count"] >= 1
    mock_task.assert_called_once()

@patch("app.services.ai_memory_service.process_memory_embeddings")
def test_upload_file_authenticated(mock_task, auth_client: TestClient, test_workspace):
    file_content = b"This is a text document uploaded via file upload endpoint. It should be parsed cleanly."
    file_obj = io.BytesIO(file_content)
    
    response = auth_client.post(
        f"/api/v1/workspaces/{test_workspace.id}/ai/upload",
        files={"file": ("test_doc.txt", file_obj, "text/plain")}
    )
    
    assert response.status_code == 202
    data = response.json()
    assert "memory_id" in data
    assert data["embedding_status"] in ["pending", "processing"]
    assert data["chunk_count"] >= 1
    mock_task.assert_called_once()
