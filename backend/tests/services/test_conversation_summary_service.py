import uuid
from unittest.mock import Mock, patch
import pytest

from app.models.conversation_message import ConversationMessage
from app.models.enums import ConversationRole
from app.services.conversation_service import ConversationService
from app.services.conversation_summary_service import ConversationSummaryService


@pytest.mark.asyncio
async def test_maybe_summarize_under_threshold(db_session, test_workspace, test_user):
    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)

    # Add 5 messages (under default threshold 30)
    for i in range(5):
        conv_service.repo.create_message(conv.id, ConversationRole.USER, f"Message {i}", commit=True)

    service = ConversationSummaryService(db_session)
    summary = await service.maybe_summarize(conv.id)
    assert summary is None


@patch("app.services.conversation_summary_service.settings")
@pytest.mark.asyncio
async def test_maybe_summarize_over_threshold(mock_settings, db_session, test_workspace, test_user):
    mock_settings.chat_summary_enabled = True
    mock_settings.chat_summary_trigger_messages = 5
    mock_settings.chat_summary_keep_recent_messages = 2
    mock_settings.chat_summary_max_characters = 6000

    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)

    # Add 8 messages (exceeds trigger 5)
    for i in range(8):
        conv_service.repo.create_message(conv.id, ConversationRole.USER if i % 2 == 0 else ConversationRole.ASSISTANT, f"Message {i}", commit=True)

    from unittest.mock import AsyncMock
    mock_gen_result = AsyncMock()

    mock_gen_result.model = "llama-3.3-70b-versatile"
    from app.services.ai.schemas import AIResponse
    mock_gen_result.generate.return_value = AIResponse(
        content="Summary of earlier messages 0 to 5.",
        model="llama-3.3-70b-versatile",
        provider="groq"
    )

    service = ConversationSummaryService(db_session, ai_provider=mock_gen_result)
    summary = await service.maybe_summarize(conv.id)
    assert summary is not None
    assert summary.summary == "Summary of earlier messages 0 to 5."
    assert summary.covered_message_count == 6  # 8 - 2 recent = 6

    # Verify get_history_with_summary prepends summary
    all_msgs = conv_service.repo.list_messages(conv.id)
    recent_msgs = all_msgs[-2:]
    history = await service.get_history_with_summary(conv.id, recent_msgs)
    assert len(history) == 4  # 2 summary messages + 2 recent messages
    assert "EARLIER CONVERSATION SUMMARY" in history[0]["content"]
    assert history[2]["content"] == "Message 6"
    assert history[3]["content"] == "Message 7"
