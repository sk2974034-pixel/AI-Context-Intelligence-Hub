import uuid
from datetime import datetime, timezone, timedelta
import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.models.conversation import Conversation
from app.models.conversation_message import ConversationMessage
from app.models.enums import ConversationRole
from app.repositories.conversation_repository import ConversationRepository
from app.exceptions.conversation import ConversationError


def test_create_conversation(db_session, test_workspace, test_user):
    repo = ConversationRepository(db_session)
    conv = repo.create_conversation(
        workspace_id=test_workspace.id,
        created_by=test_user.id,
        title="Test Conversation",
    )
    assert conv.id is not None
    assert conv.workspace_id == test_workspace.id
    assert conv.created_by == test_user.id
    assert conv.title == "Test Conversation"
    assert conv.last_message_at is None


def test_list_conversations_ordering(db_session, test_workspace, test_user):
    repo = ConversationRepository(db_session)
    
    # Conv 1: Created earlier, no messages
    conv1 = repo.create_conversation(test_workspace.id, test_user.id, "Conv 1")
    # Conv 2: Created later, has recent message
    conv2 = repo.create_conversation(test_workspace.id, test_user.id, "Conv 2")
    # Conv 3: Has most recent message
    conv3 = repo.create_conversation(test_workspace.id, test_user.id, "Conv 3")
    
    now = datetime.now(timezone.utc)
    repo.touch_conversation(conv2, last_message_at=now - timedelta(minutes=5))
    repo.touch_conversation(conv3, last_message_at=now)
    
    convs = repo.list_conversations(test_workspace.id)
    assert len(convs) >= 3
    # Ordered by last_message_at desc, then created_at desc
    assert convs[0].id == conv3.id
    assert convs[1].id == conv2.id
    assert convs[2].id == conv1.id


def test_update_title(db_session, test_workspace, test_user):
    repo = ConversationRepository(db_session)
    conv = repo.create_conversation(test_workspace.id, test_user.id, "Old Title")
    updated = repo.update_title(conv, "New Title")
    assert updated.title == "New Title"


def test_create_and_list_messages(db_session, test_workspace, test_user):
    repo = ConversationRepository(db_session)
    conv = repo.create_conversation(test_workspace.id, test_user.id, "Msg Test")
    
    msg1 = repo.create_message(
        conversation_id=conv.id,
        role=ConversationRole.USER,
        content="Hello AI",
    )
    msg2 = repo.create_message(
        conversation_id=conv.id,
        role=ConversationRole.ASSISTANT,
        content="Hello User",
        model="llama-3.3-70b-versatile",
        context_used=True,
        generation_time_ms=120.5,
    )
    
    msgs = repo.list_messages(conv.id)
    assert len(msgs) == 2
    assert msgs[0].id == msg1.id
    assert msgs[0].role == ConversationRole.USER
    assert msgs[1].id == msg2.id
    assert msgs[1].role == ConversationRole.ASSISTANT
    assert msgs[1].model == "llama-3.3-70b-versatile"


def test_idempotent_retrieval_by_client_message_id(db_session, test_workspace, test_user):
    repo = ConversationRepository(db_session)
    conv = repo.create_conversation(test_workspace.id, test_user.id, "Idempotency Test")
    client_id = uuid.uuid4()
    
    msg = repo.create_message(
        conversation_id=conv.id,
        role=ConversationRole.USER,
        content="Idempotent question",
        client_message_id=client_id,
    )
    
    found = repo.get_message_by_client_id(conv.id, client_id)
    assert found is not None
    assert found.id == msg.id
    assert found.client_message_id == client_id


from unittest.mock import patch

def test_repository_rollback_on_error(db_session):
    repo = ConversationRepository(db_session)
    with patch.object(db_session, "commit", side_effect=SQLAlchemyError("Mock DB Error")):
        with pytest.raises(ConversationError):
            repo.create_conversation(workspace_id=uuid.uuid4(), created_by=uuid.uuid4())
