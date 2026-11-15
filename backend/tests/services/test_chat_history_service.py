import uuid
from app.models.conversation_message import ConversationMessage
from app.models.enums import ConversationRole
from app.services.chat_history_service import ChatHistoryService


def test_system_messages_excluded():
    service = ChatHistoryService()
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there"},
    ]
    history = service.build_history(messages, include_system=False)
    assert len(history) == 2
    assert all(m["role"] != "system" for m in history)


def test_history_trimmed_by_max_messages():
    service = ChatHistoryService()
    messages = [
        {"role": "user", "content": "Q1"},
        {"role": "assistant", "content": "A1"},
        {"role": "user", "content": "Q2"},
        {"role": "assistant", "content": "A2"},
    ]
    # Trim to 2 max messages -> should keep Q2 and A2
    history = service.build_history(messages, max_messages=2)
    assert len(history) == 2
    assert history[0]["content"] == "Q2"
    assert history[1]["content"] == "A2"


def test_history_trimmed_by_max_characters():
    service = ChatHistoryService()
    messages = [
        {"role": "user", "content": "Long message 1 that takes up space."},
        {"role": "assistant", "content": "Long answer 1 that takes up space."},
        {"role": "user", "content": "Short Q2"},
        {"role": "assistant", "content": "Short A2"},
    ]
    # Trim by characters so the first pair is dropped
    history = service.build_history(messages, max_messages=10, max_characters=25)
    assert len(history) <= 2
    assert history[-1]["content"] == "Short A2"


def test_orphaned_assistant_response_dropped():
    service = ChatHistoryService()
    messages = [
        {"role": "user", "content": "Q1"},
        {"role": "assistant", "content": "A1"},
        {"role": "user", "content": "Q2"},
        {"role": "assistant", "content": "A2"},
    ]
    # If we trim 3 messages from the end, we'd get [A1, Q2, A2] where A1 is orphaned.
    # The service should drop A1 so history starts cleanly with Q2.
    history = service.build_history(messages, max_messages=3)
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[0]["content"] == "Q2"


def test_role_names_normalized_for_gemini():
    service = ChatHistoryService()
    messages = [
        {"role": "human", "content": "I am human"},
        {"role": "model", "content": "I am model"},
        {"role": "ai", "content": "I am ai"},
    ]
    history = service.build_history(messages)
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"
    assert history[2]["role"] == "assistant"
