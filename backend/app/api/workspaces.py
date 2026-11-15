import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from app.dependencies.auth import CurrentUser, DbSession
from app.models.user import User
from app.models.workspace import Workspace, WorkspaceMember, WorkspaceRole
from app.schemas.workspace import (
    AddMemberRequest,
    MemberResponse,
    UpdateMemberRoleRequest,
    WorkspaceCreate,
    WorkspaceResponse,
    WorkspaceUpdate,
)

router = APIRouter(prefix="/workspaces", tags=["Workspaces"])


def get_membership(
    db: DbSession, workspace_id: uuid.UUID, user_id: uuid.UUID
) -> WorkspaceMember:
    membership = db.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user_id,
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


def workspace_response(
    workspace: Workspace, membership: WorkspaceMember
) -> WorkspaceResponse:
    return WorkspaceResponse(
        id=workspace.id,
        name=workspace.name,
        description=workspace.description,
        owner_id=workspace.owner_id,
        created_at=workspace.created_at,
        role=membership.role,
    )


@router.post("", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
def create_workspace(
    payload: WorkspaceCreate, current_user: CurrentUser, db: DbSession
) -> WorkspaceResponse:
    workspace = Workspace(
        name=payload.name,
        description=payload.description,
        owner_id=current_user.id,
    )
    membership = WorkspaceMember(
        workspace=workspace,
        user_id=current_user.id,
        role=WorkspaceRole.ADMIN,
    )
    db.add_all([workspace, membership])
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Unable to create workspace membership",
        ) from None
    db.refresh(workspace)
    db.refresh(membership)
    return workspace_response(workspace, membership)


@router.get("", response_model=list[WorkspaceResponse])
def list_workspaces(
    current_user: CurrentUser, db: DbSession
) -> list[WorkspaceResponse]:
    rows = db.execute(
        select(Workspace, WorkspaceMember)
        .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
        .where(WorkspaceMember.user_id == current_user.id)
        .order_by(Workspace.created_at.desc())
    ).all()
    return [workspace_response(workspace, membership) for workspace, membership in rows]


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
def workspace_details(
    workspace_id: uuid.UUID, current_user: CurrentUser, db: DbSession
) -> WorkspaceResponse:
    membership = get_membership(db, workspace_id, current_user.id)
    workspace = db.get(Workspace, workspace_id)
    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found"
        )
    return workspace_response(workspace, membership)


@router.patch("/{workspace_id}", response_model=WorkspaceResponse)
def update_workspace(
    workspace_id: uuid.UUID,
    payload: WorkspaceUpdate,
    current_user: CurrentUser,
    db: DbSession,
) -> WorkspaceResponse:
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role != WorkspaceRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace admins may update workspace settings",
        )
    workspace = db.get(Workspace, workspace_id)
    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found"
        )
    if payload.name is not None:
        workspace.name = payload.name
    if payload.description is not None:
        workspace.description = payload.description
    db.commit()
    db.refresh(workspace)
    return workspace_response(workspace, membership)


@router.delete("/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workspace(
    workspace_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> None:
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role != WorkspaceRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace admins may delete the workspace",
        )
    workspace = db.get(Workspace, workspace_id)
    if workspace is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found"
        )
    db.delete(workspace)
    db.commit()

    # Clean up all vector embeddings belonging to this workspace
    try:
        from app.engine.qdrant import QdrantEngine
        QdrantEngine().delete_workspace_chunks(workspace_id)
    except Exception as exc:
        pass


@router.post(
    "/{workspace_id}/members",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_member(
    workspace_id: uuid.UUID,
    payload: AddMemberRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> MemberResponse:
    requester_membership = get_membership(db, workspace_id, current_user.id)
    if requester_membership.role != WorkspaceRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace admins may add members",
        )

    user = db.scalar(select(User).where(User.email == payload.email))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No registered user has this email",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This user account is inactive",
        )

    existing = db.scalar(
        select(WorkspaceMember.id).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user.id,
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This user is already a workspace member",
        )

    membership = WorkspaceMember(
        workspace_id=workspace_id, user_id=user.id, role=payload.role
    )
    db.add(membership)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This user is already a workspace member",
        ) from None
    db.refresh(membership)
    return MemberResponse(
        id=membership.id,
        user=user,
        role=membership.role,
        joined_at=membership.joined_at,
    )


@router.get("/{workspace_id}/members", response_model=list[MemberResponse])
def list_members(
    workspace_id: uuid.UUID, current_user: CurrentUser, db: DbSession
) -> list[MemberResponse]:
    get_membership(db, workspace_id, current_user.id)
    memberships = db.scalars(
        select(WorkspaceMember)
        .options(joinedload(WorkspaceMember.user))
        .where(WorkspaceMember.workspace_id == workspace_id)
        .order_by(WorkspaceMember.joined_at)
    ).all()
    return [
        MemberResponse(
            id=membership.id,
            user=membership.user,
            role=membership.role,
            joined_at=membership.joined_at,
        )
        for membership in memberships
    ]


@router.patch("/{workspace_id}/members/{user_id}", response_model=MemberResponse)
def update_member_role(
    workspace_id: uuid.UUID,
    user_id: uuid.UUID,
    payload: UpdateMemberRoleRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> MemberResponse:
    requester_membership = get_membership(db, workspace_id, current_user.id)
    if requester_membership.role != WorkspaceRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace admins may change member roles",
        )
    workspace = db.get(Workspace, workspace_id)
    if workspace is not None and workspace.owner_id == user_id and payload.role != WorkspaceRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The workspace owner must retain the admin role",
        )

    target_membership = db.scalar(
        select(WorkspaceMember)
        .options(joinedload(WorkspaceMember.user))
        .where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user_id,
        )
    )
    if target_membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace member not found",
        )
    target_membership.role = payload.role
    db.commit()
    db.refresh(target_membership)
    return MemberResponse(
        id=target_membership.id,
        user=target_membership.user,
        role=target_membership.role,
        joined_at=target_membership.joined_at,
    )


@router.delete("/{workspace_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(
    workspace_id: uuid.UUID,
    user_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> None:
    requester_membership = get_membership(db, workspace_id, current_user.id)
    if requester_membership.role != WorkspaceRole.ADMIN and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only workspace admins may remove other members",
        )
    workspace = db.get(Workspace, workspace_id)
    if workspace is not None and workspace.owner_id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The workspace owner cannot be removed from the workspace",
        )

    target_membership = db.scalar(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user_id,
        )
    )
    if target_membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace member not found",
        )
    db.delete(target_membership)
    db.commit()
