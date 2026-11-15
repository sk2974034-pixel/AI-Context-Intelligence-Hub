import asyncio
import json
import uuid
from unittest.mock import Mock, patch
import pytest

from app.exceptions import AIRateLimitError, AITimeoutError
from app.models.conversation_message import ConversationMessage
from app.models.enums import ConversationRole
from app.services.conversation_service import ConversationService
from app.services.streaming_chat_service import StreamingChatService


@pytest.mark.asyncio
async def test_stream_message_success(db_session, test_workspace, test_user):
    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)

    mock_context_service = Mock()
    mock_context_service.retrieve_context.return_value = {
        "context": "Here is the relevant document content.",
        "sources": [{"memory_id": str(uuid.uuid4()), "title": "Test Doc", "chunk_id": str(uuid.uuid4()), "score": 0.85, "content": "Relevant content."}],
    }
    mock_gen_result_service = Mock()
    mock_gen_result_service.model = "llama-3.3-70b-versatile"
    from app.services.ai.schemas import AIStreamChunk
    async def mock_stream(*args, **kwargs):
        for token in ["Hello", " ", "world", "!"]:
            yield AIStreamChunk(text=token)
        
    mock_gen_result_service.stream.side_effect = mock_stream

    service = StreamingChatService(
        db=db_session,
        context_service=mock_context_service,
        ai_provider=mock_gen_result_service,
    )

    events = []
    async for event in service.stream_message(
        workspace_id=test_workspace.id,
        conversation_id=conv.id,
        user_id=test_user.id,
        message="Say hello",
    ):
        events.append(event)

    assert len(events) >= 5
    types = [json.loads(e.replace("data: ", "").strip())["type"] for e in events]
    assert "metadata" in types
    assert "sources" in types
    assert "token" in types
    assert "done" in types
    assert "close" in types

    # Check DB message saved
    msgs = conv_service.repo.list_messages(conv.id)
    assert len(msgs) == 2
    assert msgs[0].role == ConversationRole.USER
    assert msgs[1].role == ConversationRole.ASSISTANT
    assert msgs[1].content == "Hello world!"


@pytest.mark.asyncio
async def test_stream_message_no_context(db_session, test_workspace, test_user):
    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)

    mock_context_service = Mock()
    mock_context_service.retrieve_context.return_value = {
        "context": "",
        "sources": [],
    }
    mock_gen_result_service = Mock()
    mock_gen_result_service.model = "llama-3.3-70b-versatile"

    service = StreamingChatService(
        db=db_session,
        context_service=mock_context_service,
        ai_provider=mock_gen_result_service,
    )

    events = []
    async for event in service.stream_message(
        workspace_id=test_workspace.id,
        conversation_id=conv.id,
        user_id=test_user.id,
        message="What is X?",
    ):
        events.append(event)

    types = [json.loads(e.replace("data: ", "").strip())["type"] for e in events]
    assert "metadata" in types
    assert "sources" in types
    assert "token" in types
    assert "done" in types

    msgs = conv_service.repo.list_messages(conv.id)
    assert len(msgs) == 2
    assert msgs[1].context_used is False
    assert "could not find enough information" in msgs[1].content.lower()


@pytest.mark.asyncio
async def test_stream_message_gemini_error(db_session, test_workspace, test_user):
    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)

    mock_context_service = Mock()
    mock_context_service.retrieve_context.return_value = {
        "context": "Context content",
        "sources": [{"memory_id": str(uuid.uuid4()), "title": "Doc", "chunk_id": str(uuid.uuid4()), "score": 0.9, "content": "Context content"}],
    }
    mock_gen_result_service = Mock()
    mock_gen_result_service.model = "llama-3.3-70b-versatile"
    mock_gen_result_service.stream.side_effect = AIRateLimitError("Rate limit exceeded")

    service = StreamingChatService(
        db=db_session,
        context_service=mock_context_service,
        ai_provider=mock_gen_result_service,
    )

    events = []
    async for event in service.stream_message(
        workspace_id=test_workspace.id,
        conversation_id=conv.id,
        user_id=test_user.id,
        message="Test query",
    ):
        events.append(event)

    types = [json.loads(e.replace("data: ", "").strip())["type"] for e in events]
    assert "error" in types
    assert "close" in types
    
    error_payloads = [json.loads(e.replace("data: ", "").strip()) for e in events if "error" in e]
    assert error_payloads[0]["code"] == "AI_RATE_LIMITED"
    assert "Rate limit exceeded" not in str(events)
    
    msgs = conv_service.repo.list_messages(conv.id)
    assert len(msgs) == 1
    assert msgs[0].role == ConversationRole.USER


@pytest.mark.asyncio
async def test_stream_message_greeting(db_session, test_workspace, test_user):
    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)

    mock_context_service = Mock()
    mock_gen_result_service = Mock()
    mock_gen_result_service.model = "llama-3.3-70b-versatile"

    service = StreamingChatService(
        db=db_session,
        context_service=mock_context_service,
        ai_provider=mock_gen_result_service,
    )

    events = []
    async for event in service.stream_message(
        workspace_id=test_workspace.id,
        conversation_id=conv.id,
        user_id=test_user.id,
        message="hii",
    ):
        events.append(event)

    mock_context_service.retrieve_context.assert_not_called()
    mock_gen_result_service.stream.assert_not_called()

    types = [json.loads(e.replace("data: ", "").strip())["type"] for e in events]
    assert types == ["metadata", "token", "done", "close"]

    msgs = conv_service.repo.list_messages(conv.id)
    assert len(msgs) == 2
    assert msgs[0].role == ConversationRole.USER
    assert msgs[1].role == ConversationRole.ASSISTANT
    assert "Hello!" in msgs[1].content
    assert msgs[1].context_used is False
    assert len(msgs[1].sources or []) == 0


@pytest.mark.asyncio
async def test_stream_message_workspace_isolation(db_session, test_workspace, test_user):
    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)

    service = StreamingChatService(db=db_session)
    random_workspace_id = uuid.uuid4()

    events = []
    async for event in service.stream_message(
        workspace_id=random_workspace_id,
        conversation_id=conv.id,
        user_id=test_user.id,
        message="Hello",
    ):
        events.append(event)

    types = [json.loads(e.replace("data: ", "").strip())["type"] for e in events]
    assert "error" in types
    assert "close" in types
    error_payloads = [json.loads(e.replace("data: ", "").strip()) for e in events if "error" in e]
    assert error_payloads[0]["code"] == "ConversationNotFoundError"


@pytest.mark.asyncio
async def test_stream_message_auth_isolation(db_session, test_workspace, test_user):
    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)

    service = StreamingChatService(db=db_session)
    random_user_id = uuid.uuid4()

    events = []
    async for event in service.stream_message(
        workspace_id=test_workspace.id,
        conversation_id=conv.id,
        user_id=random_user_id,
        message="Hello",
    ):
        events.append(event)

    types = [json.loads(e.replace("data: ", "").strip())["type"] for e in events]
    assert "error" in types
    assert "close" in types
    error_payloads = [json.loads(e.replace("data: ", "").strip()) for e in events if "error" in e]
    assert error_payloads[0]["code"] == "ConversationAccessDeniedError"


