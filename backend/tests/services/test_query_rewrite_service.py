from unittest.mock import Mock, patch
from app.services.query_rewrite_service import QueryRewriteService


def test_pronoun_follow_up_triggers_rewrite():
    from unittest.mock import AsyncMock
    mock_gen_result = AsyncMock()
    mock_gen_result.model = "llama-3.3-70b-versatile"
    from app.services.ai.schemas import AIResponse
    mock_gen_result.generate.return_value = AIResponse(content="What is the training data for Artificial Intelligence?", model="llama-3.3-70b-versatile", provider="groq")

    service = QueryRewriteService(ai_provider=mock_gen_result)
    history = [
        {"role": "user", "content": "What is Artificial Intelligence?"},
        {"role": "assistant", "content": "AI is the simulation of human intelligence."},
    ]
    
    question = "Explain it in simple words."
    rewritten = service.rewrite_query(question, history)
    
    assert service.is_dependent(question, history) is True
    assert rewritten == "What is the training data for Artificial Intelligence?"
    mock_gen_result.generate.assert_called_once()


def test_short_follow_up_triggers_rewrite():
    from unittest.mock import AsyncMock
    mock_gen_result = AsyncMock()
    mock_gen_result.model = "llama-3.3-70b-versatile"
    from app.services.ai.schemas import AIResponse
    mock_gen_result.generate.return_value = AIResponse(content="Can you give an example of Artificial Intelligence?", model="llama-3.3-70b-versatile", provider="groq")

    service = QueryRewriteService(ai_provider=mock_gen_result)
    history = [
        {"role": "user", "content": "What is Artificial Intelligence?"},
        {"role": "assistant", "content": "AI is the simulation of human intelligence."},
    ]
    
    question = "Example?"
    rewritten = service.rewrite_query(question, history)
    
    assert service.is_dependent(question, history) is True
    assert rewritten == "Can you give an example of Artificial Intelligence?"


def test_standalone_question_not_rewritten():
    from unittest.mock import AsyncMock
    mock_gen_result = AsyncMock()
    mock_gen_result.model = "llama-3.3-70b-versatile"
    service = QueryRewriteService(ai_provider=mock_gen_result)
    history = [
        {"role": "user", "content": "What is Artificial Intelligence?"},
        {"role": "assistant", "content": "AI is the simulation of human intelligence."},
    ]
    
    question = "What is Quantum Computing in modern physics?"
    rewritten = service.rewrite_query(question, history)
    
    assert service.is_dependent(question, history) is False
    assert rewritten == question
    mock_gen_result.generate.assert_not_called()


def test_rewrite_failure_falls_back_to_original():
    from unittest.mock import AsyncMock
    mock_gen_result = AsyncMock()
    mock_gen_result.model = "llama-3.3-70b-versatile"
    mock_gen_result.generate.side_effect = Exception("API error")

    service = QueryRewriteService(ai_provider=mock_gen_result)
    history = [
        {"role": "user", "content": "What is Artificial Intelligence?"},
        {"role": "assistant", "content": "AI is the simulation of human intelligence."},
    ]
    
    question = "Explain it."
    rewritten = service.rewrite_query(question, history)
    
    # Even if API error occurs during rewriting, it should fall back to the original question
    assert rewritten == "Explain it."
