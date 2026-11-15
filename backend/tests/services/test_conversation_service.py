import uuid
from unittest.mock import Mock
import pytest

from app.models.user import User
from app.models.workspace import WorkspaceMember, WorkspaceRole
from app.models.enums import ConversationRole
from app.services.conversation_service import ConversationService
from app.exceptions.conversation import ConversationAccessDeniedError


def test_auto_title_generated_from_first_message(db_session, test_workspace, test_user):
    service = ConversationService(db_session)
    conv = service.create_conversation(test_workspace.id, test_user.id)
    assert conv.title == "New Conversation"
    
    mock_context_service = Mock()
    mock_context_service.retrieve_context.return_value = {
        "context": "AI context content.",
        "sources": [{"memory_id": str(uuid.uuid4()), "title": "Doc", "chunk_id": str(uuid.uuid4()), "score": 0.9, "content": "AI context content."}]
    }
    mock_gen_result_service = Mock()
    mock_gen_result_service.model = "llama-3.3-70b-versatile"
    from app.services.ai.schemas import AIResponse
    mock_gen_result_service.generate.return_value = AIResponse(
        content="AI is simulated intelligence.",
        model="llama-3.3-70b-versatile",
        provider="groq"
    )
    
    service.context_service = mock_context_service
    service.gemini_service = mock_gen_result_service
    
    service.send_message(
        workspace_id=test_workspace.id,
        conversation_id=conv.id,
        user_id=test_user.id,
        message="What is Artificial Intelligence?",
    )
    
    db_session.refresh(conv)
    assert conv.title != "New Conversation"
    assert "Artificial Intelligence" in conv.title


def test_idempotent_send_message(db_session, test_workspace, test_user):
    service = ConversationService(db_session)
    conv = service.create_conversation(test_workspace.id, test_user.id)
    client_id = uuid.uuid4()
    
    mock_context_service = Mock()
    mock_context_service.retrieve_context.return_value = {
        "context": "AI context content.",
        "sources": [{"memory_id": str(uuid.uuid4()), "title": "Doc", "chunk_id": str(uuid.uuid4()), "score": 0.9, "content": "AI context content."}]
    }
    mock_gen_result_service = Mock()
    mock_gen_result_service.model = "llama-3.3-70b-versatile"
    from app.services.ai.schemas import AIResponse
    mock_gen_result_service.generate.return_value = AIResponse(
        content="First generated answer.",
        model="llama-3.3-70b-versatile",
        provider="groq"
    )
    
    service.context_service = mock_context_service
    service.gemini_service = mock_gen_result_service
    
    res1 = service.send_message(
        workspace_id=test_workspace.id,
        conversation_id=conv.id,
        user_id=test_user.id,
        message="Test question",
        client_message_id=client_id,
    )
    
    # Reset mock call count to verify Gemini is NOT called on retry
    mock_gen_result_service.generate_conversational_answer.reset_mock()
    
    res2 = service.send_message(
        workspace_id=test_workspace.id,
        conversation_id=conv.id,
        user_id=test_user.id,
        message="Test question",
        client_message_id=client_id,
    )
    
    assert res1["assistant_message_id"] == res2["assistant_message_id"]
    assert res1["answer"] == res2["answer"]
    mock_gen_result_service.generate_conversational_answer.assert_not_called()


def test_access_control_prevents_non_admin(db_session, test_workspace, test_user):
    service = ConversationService(db_session)
    conv = service.create_conversation(test_workspace.id, test_user.id)
    
    # Create another ordinary member (MEMBER role)
    other_user = User(
        id=uuid.uuid4(),
        full_name="Other Member",
        email="other@example.com",
        password_hash="hash",
        is_active=True,
    )
    db_session.add(other_user)
    db_session.flush()
    member = WorkspaceMember(
        id=uuid.uuid4(),
        workspace_id=test_workspace.id,
        user_id=other_user.id,
        role=WorkspaceRole.EDITOR,
    )
    db_session.add(member)
    db_session.commit()
    
    with pytest.raises(ConversationAccessDeniedError):
        service.get_conversation(test_workspace.id, conv.id, other_user.id)


def test_access_control_allows_admin(db_session, test_workspace, test_user):
    service = ConversationService(db_session)
    # Create conversation owned by test_user
    conv = service.create_conversation(test_workspace.id, test_user.id)
    
    # Create an admin user
    admin_user = User(
        id=uuid.uuid4(),
        full_name="Admin Member",
        email="admin@example.com",
        password_hash="hash",
        is_active=True,
    )
    db_session.add(admin_user)
    db_session.flush()
    member = WorkspaceMember(
        id=uuid.uuid4(),
        workspace_id=test_workspace.id,
        user_id=admin_user.id,
        role=WorkspaceRole.ADMIN,
    )
    db_session.add(member)
    db_session.commit()
    
    # Admin should be able to read conversation created by another user
    fetched = service.get_conversation(test_workspace.id, conv.id, admin_user.id)
    assert fetched.id == conv.id


def test_empty_context_returns_refusal_without_gemini(db_session, test_workspace, test_user):
    service = ConversationService(db_session)
    conv = service.create_conversation(test_workspace.id, test_user.id)
    
    mock_context_service = Mock()
    mock_context_service.retrieve_context.return_value = {"context": "", "sources": []}
    mock_gen_result_service = Mock()
    mock_gen_result_service.model = "llama-3.3-70b-versatile"
    
    service.context_service = mock_context_service
    service.gemini_service = mock_gen_result_service
    
    res = service.send_message(
        workspace_id=test_workspace.id,
        conversation_id=conv.id,
        user_id=test_user.id,
        message="What is unknown topic?",
    )
    
    assert res["context_used"] is False
    assert "I could not find enough information" in res["answer"]
    assert res["source_count"] == 0
    assert res["model"] is None
    mock_gen_result_service.generate_conversational_answer.assert_not_called()
