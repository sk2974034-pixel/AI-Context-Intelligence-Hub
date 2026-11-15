import uuid
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.models.memory import Memory
from app.models.chunk import Chunk
from app.engine.qdrant import QdrantSearchResult

def test_semantic_search_authenticated(auth_client: TestClient, test_workspace, db_session):
    # 1. Create a test memory and chunk in the DB
    memory_id = uuid.uuid4()
    chunk_id = uuid.uuid4()
    
    memory = Memory(
        id=memory_id,
        workspace_id=test_workspace.id,
        title="Python Architecture Guide",
        content="FastAPI is a modern web framework for building APIs with Python 3.8+ based on standard Python type hints.",
        memory_type="doc",
        source="doc",
        tags=["python", "fastapi"]
    )
    db_session.add(memory)
    
    chunk = Chunk(
        id=chunk_id,
        memory_id=memory_id,
        workspace_id=test_workspace.id,
        chunk_index=0,
        content="FastAPI is a modern web framework for building APIs with Python 3.8+ based on standard Python type hints.",
        vector_id=str(chunk_id)
    )
    db_session.add(chunk)
    db_session.commit()
    
    # 2. Mock QdrantEngine.search and EmbeddingEngine.generate_embedding
    mock_qdrant_results = [
        QdrantSearchResult(
            chunk_id=str(chunk_id),
            score=0.85,
            content=chunk.content,
            payload={
                "memory_id": str(memory_id),
                "workspace_id": str(test_workspace.id),
                "text": chunk.content,
                "chunk_index": 0
            }
        )
    ]
    
    with patch("app.engine.embeddings.EmbeddingEngine.generate_embedding", return_value=[0.1] * 384), \
         patch("app.engine.qdrant.QdrantEngine.search", return_value=mock_qdrant_results):
        
        response = auth_client.post(
            f"/api/v1/workspaces/{test_workspace.id}/ai/semantic-search",
            json={
                "query": "FastAPI framework",
                "limit": 5,
                "similarity_threshold": 0.5,
                "hybrid": True
            }
        )
        
        assert response.status_code == 200
        results = response.json()
        assert len(results) == 1
        res = results[0]
        assert res["memory_id"] == str(memory_id)
        assert res["title"] == "Python Architecture Guide"
        # Verify best_score with hybrid keyword boosting (0.85 + boost)
        assert res["best_score"] >= 0.85
        # Verify matched_chunks and highlighted_text
        assert len(res["matched_chunks"]) == 1
        chunk_match = res["matched_chunks"][0]
        assert "FastAPI" in chunk_match["highlighted_text"] or "framework" in chunk_match["highlighted_text"]
