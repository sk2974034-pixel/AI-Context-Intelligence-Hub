import uuid
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.models.memory import Memory
from app.models.workspace import WorkspaceMember, WorkspaceRole
from app.models.user import User
from app.schemas.memory import MemoryResponse
from app.tasks.embeddings import _update_status
from app.security.token import create_access_token


def test_memory_response_serialization_includes_embedding_status():
    mem_id = uuid.uuid4()
    ws_id = uuid.uuid4()
    user_id = uuid.uuid4()
    
    # Mock an ORM memory object
    mem = MagicMock()
    mem.id = mem_id
    mem.workspace_id = ws_id
    mem.title = "Sample Document.pdf"
    mem.content = "Sample content"
    mem.memory_type = "document"
    mem.source = "upload"
    mem.tags = ["test"]
    mem.embedding_status = "completed"
    mem.file_path = "uploads/sample.pdf"
    mem.metadata_ = {"char_count": 100}
    mem.is_archived = False
    mem.created_by = user_id
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    mem.created_at = now
    mem.updated_at = now

    resp = MemoryResponse.model_validate(mem)
    data = resp.model_dump(by_alias=True)
    
    assert data["embedding_status"] == "completed"
    assert data["file_path"] == "uploads/sample.pdf"
    assert data["title"] == "Sample Document.pdf"
    assert data["metadata"] == {"char_count": 100}


def test_viewer_role_cannot_create_or_delete_memory(client: TestClient, db_session, test_workspace):
    # Create a viewer user
    viewer_user = User(
        id=uuid.uuid4(),
        full_name="Viewer User",
        email="viewer@example.com",
        password_hash="hashedpassword",
        is_active=True,
    )
    db_session.add(viewer_user)
    db_session.flush()

    membership = WorkspaceMember(
        id=uuid.uuid4(),
        workspace_id=test_workspace.id,
        user_id=viewer_user.id,
        role=WorkspaceRole.VIEWER,
    )
    db_session.add(membership)
    db_session.commit()

    from app.dependencies.auth import get_current_user
    from app.main import app
    app.dependency_overrides[get_current_user] = lambda: viewer_user

    try:
        # Viewer should be blocked from creating memory
        res = client.post(
            f"/api/v1/workspaces/{test_workspace.id}/memories",
            json={"title": "Viewer Doc", "content": "Viewer Content", "tags": []}
        )
        assert res.status_code == 403
        assert "Viewers have read-only access" in res.json()["detail"]

        # Viewer should be blocked from uploading
        res2 = client.post(
            f"/api/v1/workspaces/{test_workspace.id}/ai/upload/text",
            json={"title": "Text", "content": "Content"}
        )
        assert res2.status_code == 403
    finally:
        app.dependency_overrides.clear()


def test_owner_cannot_be_removed(client: TestClient, db_session, test_workspace, test_user):
    from app.dependencies.auth import get_current_user
    from app.main import app
    app.dependency_overrides[get_current_user] = lambda: test_user

    try:
        # Attempt to remove the workspace owner
        res = client.delete(f"/api/v1/workspaces/{test_workspace.id}/members/{test_user.id}")
        assert res.status_code == 400
        assert "workspace owner cannot be removed" in res.json()["detail"]
    finally:
        app.dependency_overrides.clear()


def test_owner_role_cannot_be_demoted(client: TestClient, db_session, test_workspace, test_user):
    from app.dependencies.auth import get_current_user
    from app.main import app
    app.dependency_overrides[get_current_user] = lambda: test_user

    try:
        # Attempt to demote owner to viewer
        res = client.patch(
            f"/api/v1/workspaces/{test_workspace.id}/members/{test_user.id}",
            json={"role": "viewer"}
        )
        assert res.status_code == 400
        assert "workspace owner must retain the admin role" in res.json()["detail"]
    finally:
        app.dependency_overrides.clear()


def test_auth_bearer_token(client: TestClient, test_user, test_workspace):
    token = create_access_token(test_user.id)
    
    # Request with Authorization Bearer header
    res = client.get(
        f"/api/v1/workspaces/{test_workspace.id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 200
    assert res.json()["id"] == str(test_workspace.id)


def test_status_update_with_error_preservation(db_session, test_workspace, test_user):
    mem = Memory(
        id=uuid.uuid4(),
        workspace_id=test_workspace.id,
        title="Error Doc",
        content="Some text",
        memory_type="document",
        source="upload",
        tags=[],
        embedding_status="processing",
        created_by=test_user.id,
        metadata_={},
    )
    db_session.add(mem)
    db_session.commit()

    _update_status(db_session, mem.id, "failed", error_message="Qdrant connection timeout")

    db_session.refresh(mem)
    assert mem.embedding_status == "failed"
    assert mem.metadata_["error"] == "Qdrant connection timeout"

