import uuid
from fastapi import HTTPException, status
from sqlalchemy import select

from app.dependencies.auth import CurrentUser, DbSession
from app.models.workspace import Workspace, WorkspaceMember


def require_workspace_member(
    workspace_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> WorkspaceMember:
    """Ensure current user is a member of the requested workspace."""
    membership = db.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == current_user.id,
        )
    )
    if membership is None:
        workspace_exists = db.scalar(
            select(Workspace.id).where(Workspace.id == workspace_id)
        )
        if workspace_exists is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found"
            )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this workspace",
        )
    return membership
