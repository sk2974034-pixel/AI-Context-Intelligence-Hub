import uuid
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.models.memory import Memory
from app.models.chunk import Chunk

def test_list_and_get_chunks(auth_client: TestClient, test_workspace, db_session):
    memory_id = uuid.uuid4()
    chunk_id = uuid.uuid4()
    
    memory = Memory(
        id=memory_id,
        workspace_id=test_workspace.id,
        title="Chunk Test Memory",
        content="First paragraph for chunking.\n\nSecond paragraph for chunking.",
        memory_type="doc",
        source="doc",
        tags=["test"]
    )
    db_session.add(memory)
    
    chunk = Chunk(
        id=chunk_id,
        memory_id=memory_id,
        workspace_id=test_workspace.id,
        chunk_index=0,
        content="First paragraph for chunking.",
        vector_id=str(chunk_id)
    )
    db_session.add(chunk)
    db_session.commit()
    
    # Test GET /chunks
    resp_list = auth_client.get(f"/api/v1/workspaces/{test_workspace.id}/ai/chunks")
    assert resp_list.status_code == 200
    chunks_data = resp_list.json()
    assert len(chunks_data) >= 1
    assert chunks_data[0]["id"] == str(chunk_id)
    
    # Test GET /chunks/{chunk_id} with Qdrant check mocked
    with patch("app.engine.qdrant.QdrantEngine.get_chunk_by_id", return_value={"id": str(chunk_id), "vector": [0.1] * 384}):
        resp_detail = auth_client.get(f"/api/v1/workspaces/{test_workspace.id}/ai/chunks/{chunk_id}")
        assert resp_detail.status_code == 200
        detail = resp_detail.json()
        assert detail["id"] == str(chunk_id)
        assert detail["vector_id"] == str(chunk_id)
        assert detail["vector_dimensions"] == 384

def test_delete_chunk(auth_client: TestClient, test_workspace, db_session):
    memory_id = uuid.uuid4()
    chunk_id = uuid.uuid4()
    
    memory = Memory(
        id=memory_id,
        workspace_id=test_workspace.id,
        title="Delete Test Memory",
        content="To be deleted chunk content.",
        memory_type="doc",
        source="doc",
        tags=["delete"]
    )
    db_session.add(memory)
    
    chunk = Chunk(
        id=chunk_id,
        memory_id=memory_id,
        workspace_id=test_workspace.id,
        chunk_index=0,
        content="To be deleted chunk content.",
        vector_id=str(chunk_id)
    )
    db_session.add(chunk)
    db_session.commit()
    
    with patch("app.engine.qdrant.QdrantEngine.delete_chunk_by_id", return_value=None):
        resp_del = auth_client.delete(f"/api/v1/workspaces/{test_workspace.id}/ai/chunks/{chunk_id}")
        assert resp_del.status_code == 204
        
        # Verify removed from DB
        check_chunk = db_session.query(Chunk).filter(Chunk.id == chunk_id).first()
        assert check_chunk is None

@patch("app.services.ai_memory_service.process_memory_embeddings")
def test_rebuild_embeddings(mock_task, auth_client: TestClient, test_workspace, db_session):
    memory_id = uuid.uuid4()
    memory = Memory(
        id=memory_id,
        workspace_id=test_workspace.id,
        title="Rebuild Test Memory",
        content="Content to rebuild embedding for.",
        memory_type="doc",
        source="doc",
        tags=["rebuild"]
    )
    db_session.add(memory)
    db_session.commit()
    
    resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/ai/embeddings/rebuild")
    assert resp.status_code == 202
    data = resp.json()
    assert data["queued_count"] >= 1
    assert len(data["memory_ids"]) >= 1
    mock_task.assert_called()
