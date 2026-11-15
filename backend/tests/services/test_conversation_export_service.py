import json
import uuid
import pytest

from app.models.enums import ConversationRole
from app.schemas.conversation_export import ConversationExportFormat
from app.services.conversation_export_service import ConversationExportService
from app.services.conversation_service import ConversationService


def test_export_conversation_formats(db_session, test_workspace, test_user):
    conv_service = ConversationService(db_session)
    conv = conv_service.create_conversation(test_workspace.id, test_user.id)
    conv.title = "Test Export Chat"
    db_session.commit()

    conv_service.repo.create_message(
        conv.id,
        ConversationRole.USER,
        "What is AI?",
        commit=True,
    )
    conv_service.repo.create_message(
        conv.id,
        ConversationRole.ASSISTANT,
        "AI stands for Artificial Intelligence.",
        sources=[{"memory_id": str(uuid.uuid4()), "title": "Doc 1", "score": 0.95, "content": "AI definition snippet."}],
        commit=True,
    )

    service = ConversationExportService(db_session)

    # 1. Markdown
    md_content, md_type, md_filename = service.export_conversation(
        test_workspace.id, conv.id, test_user.id, ConversationExportFormat.MARKDOWN
    )
    assert md_type == "text/markdown"
    assert "Test Export Chat.md" in md_filename
    assert "# Test Export Chat" in md_content
    assert "### User" in md_content
    assert "What is AI?" in md_content
    assert "### Assistant" in md_content
    assert "Cited Sources:" in md_content
    assert "Doc 1" in md_content

    # 2. JSON
    json_content, json_type, json_filename = service.export_conversation(
        test_workspace.id, conv.id, test_user.id, ConversationExportFormat.JSON
    )
    assert json_type == "application/json"
    assert "Test Export Chat.json" in json_filename
    data = json.loads(json_content)
    assert data["title"] == "Test Export Chat"
    assert len(data["messages"]) == 2
    assert data["messages"][1]["sources"][0]["title"] == "Doc 1"

    # 3. TXT
    txt_content, txt_type, txt_filename = service.export_conversation(
        test_workspace.id, conv.id, test_user.id, ConversationExportFormat.TXT
    )
    assert txt_type == "text/plain"
    assert "Test Export Chat.txt" in txt_filename
    assert "CONVERSATION: Test Export Chat" in txt_content
    assert "[USER -" in txt_content
    assert "[ASSISTANT -" in txt_content
    assert "Doc 1" in txt_content
