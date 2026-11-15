import uuid
from unittest.mock import MagicMock, patch
import pytest

from app.services.context_answer_service import ContextAnswerService
from app.exceptions import AIGenerationError


def test_deduplicate_sources():
    service = ContextAnswerService()
    id1 = uuid.uuid4()
    id2 = uuid.uuid4()
    id3 = uuid.uuid4()

    sources = [
        {"chunk_id": str(id1), "score": 0.85, "content": "Exact duplicate text."},
        {"chunk_id": str(id1), "score": 0.95, "content": "Exact duplicate text."},  # Higher score for id1
        {"chunk_id": str(id2), "score": 0.90, "content": "Near duplicate text with different spacing.  "},
        {"chunk_id": str(id3), "score": 0.70, "content": "near duplicate text with different spacing."},  # Same content normalized
        {"chunk_id": str(uuid.uuid4()), "score": 0.60, "content": "Completely unique text."}
    ]

    deduped = service.deduplicate_sources(sources)

    assert len(deduped) == 3
    scores = [s["score"] for s in deduped]
    assert 0.95 in scores
    assert 0.90 in scores
    assert 0.60 in scores
    assert 0.70 not in scores  # Lower score near duplicate removed
    assert 0.85 not in scores  # Lower score exact duplicate removed


def test_build_context_character_budget():
    service = ContextAnswerService()
    sources = [
        {"chunk_id": str(uuid.uuid4()), "title": "Doc A", "score": 0.9, "content": "A" * 500},
        {"chunk_id": str(uuid.uuid4()), "title": "Doc B", "score": 0.8, "content": "B" * 500},
    ]

    # Set budget smaller than both docs combined
    with patch("app.services.context_answer_service.settings.rag_max_context_characters", 600):
        context = service.build_context(sources)
        assert "Doc A" in context
        assert "Doc B" not in context  # Doc B should be dropped to respect budget


def test_build_context_citations():
    service = ContextAnswerService()
    sources = [
        {"chunk_id": str(uuid.uuid4()), "title": "Test Guide", "score": 0.9, "content": "Important fact here."}
    ]

    with patch("app.services.context_answer_service.settings.rag_inline_citations", True):
        context = service.build_context(sources)
        assert "[SOURCE 1]" in context
        assert "(Citation tag: [1])" in context
        assert "Title: Test Guide" in context
        assert "Important fact here." in context


def test_answer_question_zero_context():
    service = ContextAnswerService()
    with patch.object(service, "retrieve_context", return_value={"query": "Q", "context": "", "sources": []}):
        result = service.answer_question(workspace_id=uuid.uuid4(), question="What is X?")
        assert result["context_used"] is False
        assert "could not find enough information" in result["answer"]
        assert result["model"] is None
        assert result["source_count"] == 0


def test_answer_question_dev_fallback_disabled():
    service = ContextAnswerService()
    mock_sources = [{"chunk_id": "c1", "title": "T1", "score": 0.9, "content": "Context info"}]
    with patch.object(service, "retrieve_context", return_value={"query": "Q", "context": "Context info", "sources": mock_sources}), \
         patch("app.services.context_answer_service.get_ai_provider") as mock_gen_result_cls:
        
        from unittest.mock import AsyncMock
        mock_gen_result_cls.return_value.generate = AsyncMock(side_effect=AIGenerationError("API Down"))
        with pytest.raises(AIGenerationError):
            service.answer_question(workspace_id=uuid.uuid4(), question="What is X?")
