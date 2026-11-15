import uuid
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.models.memory import Memory
from app.models.chunk import Chunk
from app.engine.qdrant import QdrantSearchResult
from app.exceptions.ai import (
    AIConfigurationError,
    AIGenerationError,
    AIRateLimitError,
    AITimeoutError,
)


def test_ask_context_question_success(auth_client: TestClient, test_workspace, db_session):
    memory_id = uuid.uuid4()
    chunk_id = uuid.uuid4()
    content_str = "Artificial Intelligence is the simulation of human intelligence in machines that are programmed to think and learn."
    
    memory = Memory(
        id=memory_id,
        workspace_id=test_workspace.id,
        title="AI Overview",
        content=content_str,
        memory_type="doc",
        source="doc",
        tags=["ai"]
    )
    db_session.add(memory)
    
    chunk = Chunk(
        id=chunk_id,
        memory_id=memory_id,
        workspace_id=test_workspace.id,
        chunk_index=0,
        content=content_str,
        vector_id=str(chunk_id)
    )
    db_session.add(chunk)
    db_session.commit()

    mock_qdrant_results = [
        QdrantSearchResult(
            chunk_id=str(chunk_id),
            score=0.92,
            content=content_str,
            payload={
                "memory_id": str(memory_id),
                "workspace_id": str(test_workspace.id),
                "text": content_str,
                "chunk_index": 0
            }
        )
    ]

    from app.services.ai.schemas import AIResponse
    mock_gen_result_resp = AIResponse(
        content="Artificial Intelligence is the simulation of human intelligence in machines that are programmed to think and learn [1].",
        model="llama-3.3-70b-versatile",
        provider="groq"
    )

    with patch("app.engine.embeddings.EmbeddingEngine.generate_embedding", return_value=[0.1] * 384), \
         patch("app.engine.qdrant.QdrantEngine.search", return_value=mock_qdrant_results), \
         patch("app.services.ai.groq_provider.GroqProvider.generate", return_value=mock_gen_result_resp):

        response = auth_client.post(
            f"/api/v1/workspaces/{test_workspace.id}/context/ask",
            json={
                "question": "What is Artificial Intelligence?",
                "top_k": 5,
                "score_threshold": 0.2
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["question"] == "What is Artificial Intelligence?"
        assert data["context_used"] is True
        assert "simulation of human intelligence" in data["answer"]
        assert len(data["sources"]) == 1
        assert data["sources"][0]["memory_id"] == str(memory_id)
        assert data["sources"][0]["chunk_id"] == str(chunk_id)
        assert data["sources"][0]["title"] == "AI Overview"
        assert data["model"] == "llama-3.3-70b-versatile"
        assert data["source_count"] == 1
        assert data["generation_time_ms"] >= 0.0


def test_ask_context_question_no_results(auth_client: TestClient, test_workspace, db_session):
    with patch("app.engine.embeddings.EmbeddingEngine.generate_embedding", return_value=[0.1] * 384), \
         patch("app.engine.qdrant.QdrantEngine.search", return_value=[]):

        response = auth_client.post(
            f"/api/v1/workspaces/{test_workspace.id}/context/ask",
            json={
                "question": "What is Quantum Computing?",
                "top_k": 5,
                "score_threshold": 0.5
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["question"] == "What is Quantum Computing?"
        assert data["context_used"] is False
        assert "I could not find enough information in this workspace" in data["answer"]
        assert len(data["sources"]) == 0
        assert data["model"] is None
        assert data["source_count"] == 0
        assert data["generation_time_ms"] == 0.0


def test_ask_context_question_unauthenticated(client: TestClient, test_workspace):
    response = client.post(
        f"/api/v1/workspaces/{test_workspace.id}/context/ask",
        json={"question": "What is AI?"}
    )
    assert response.status_code == 401


def test_ask_context_question_exception_mappings(auth_client: TestClient, test_workspace):
    # 503 Configuration Error
    with patch("app.services.context_answer_service.ContextAnswerService.answer_question", side_effect=AIConfigurationError("Config missing")):
        resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/context/ask", json={"question": "What is AI?"})
        assert resp.status_code == 503
        assert "temporarily unavailable" in resp.json()["detail"]

    # 429 Rate Limit Error
    with patch("app.services.context_answer_service.ContextAnswerService.answer_question", side_effect=AIRateLimitError("Quota exceeded")):
        resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/context/ask", json={"question": "What is AI?"})
        assert resp.status_code == 429
        assert "rate limit exceeded" in resp.json()["detail"]

    # 504 Timeout Error
    with patch("app.services.context_answer_service.ContextAnswerService.answer_question", side_effect=AITimeoutError("Timeout")):
        resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/context/ask", json={"question": "What is AI?"})
        assert resp.status_code == 504
        assert "timed out" in resp.json()["detail"]

    # 502 Bad Gateway Error
    with patch("app.services.context_answer_service.ContextAnswerService.answer_question", side_effect=AIGenerationError("Gen failed")):
        resp = auth_client.post(f"/api/v1/workspaces/{test_workspace.id}/context/ask", json={"question": "What is AI?"})
        assert resp.status_code == 502
        assert "failed to produce a valid response" in resp.json()["detail"]
