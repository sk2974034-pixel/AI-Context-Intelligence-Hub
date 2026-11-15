import uuid
import pytest

from app.models.enums import ConversationRole
from app.models.message_feedback import MessageFeedback, MessageFeedbackValue
from app.services.chat_analytics_service import ChatAnalyticsService
from app.services.conversation_service import ConversationService


def test_chat_analytics_calculation(db_session, test_workspace, test_user):
    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)

    # 2 User messages, 2 Assistant messages
    msg1 = conv_service.repo.create_message(conv.id, ConversationRole.USER, "Hello", commit=True)
    doc_id = uuid.uuid4()
    msg2 = conv_service.repo.create_message(
        conv.id,
        ConversationRole.ASSISTANT,
        "Hi there",
        sources=[{"memory_id": str(doc_id), "title": "Help Guide", "score": 0.9}],
        context_used=True,
        generation_time_ms=150.0,
        commit=True,
    )
    msg3 = conv_service.repo.create_message(conv.id, ConversationRole.USER, "Help me", commit=True)
    msg4 = conv_service.repo.create_message(
        conv.id,
        ConversationRole.ASSISTANT,
        "Sure",
        sources=[{"memory_id": str(doc_id), "title": "Help Guide", "score": 0.88}],
        context_used=True,
        generation_time_ms=250.0,
        commit=True,
    )

    # Add feedback
    fb = MessageFeedback(message_id=msg2.id, user_id=test_user.id, value=MessageFeedbackValue.HELPFUL)
    db_session.add(fb)
    db_session.commit()

    service = ChatAnalyticsService(db_session)
    stats = service.get_analytics(test_workspace.id, test_user.id)

    assert stats.conversation_count == 1
    assert stats.message_count == 4
    assert stats.user_message_count == 2
    assert stats.assistant_message_count == 2
    assert stats.average_generation_time_ms == 200.0  # (150+250)/2
    assert stats.context_used_rate == 1.0
    assert stats.no_context_rate == 0.0
    assert stats.average_source_count == 1.0
    assert stats.helpful_feedback_count == 1
    assert stats.not_helpful_feedback_count == 0
    assert len(stats.top_documents) == 1
    assert stats.top_documents[0].title == "Help Guide"
    assert stats.top_documents[0].citation_count == 2
