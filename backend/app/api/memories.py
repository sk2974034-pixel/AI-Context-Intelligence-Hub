import uuid
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from app.api.workspaces import get_membership
from app.dependencies.auth import CurrentUser, DbSession
from app.models.workspace import WorkspaceRole
from app.schemas.memory import (
    MemoryCreate,
    MemoryListResponse,
    MemoryResponse,
    MemorySearchRequest,
    MemoryUpdate,
)
from app.services.memory_service import MemoryService

router = APIRouter(
    prefix="/workspaces/{workspace_id}/memories",
    tags=["Memories"],
)


@router.post("", response_model=MemoryResponse, status_code=status.HTTP_201_CREATED)
def create_memory(
    workspace_id: uuid.UUID,
    payload: MemoryCreate,
    current_user: CurrentUser,
    db: DbSession,
) -> MemoryResponse:
    # Ensure user has access to this workspace
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role == WorkspaceRole.VIEWER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers have read-only access to this workspace",
        )
    
    service = MemoryService(db)
    memory = service.create_memory(
        workspace_id=workspace_id,
        user_id=current_user.id,
        payload=payload,
    )
    return memory


@router.get("", response_model=MemoryListResponse)
def list_memories(
    workspace_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("created_at"),
    sort_desc: bool = Query(True),
    memory_type: Optional[str] = None,
    source: Optional[str] = None,
    tags: Optional[List[str]] = Query(None),
    archived: Optional[bool] = None,
) -> MemoryListResponse:
    # Ensure user has access to this workspace
    get_membership(db, workspace_id, current_user.id)
    
    service = MemoryService(db)
    memories, total = service.list_memories(
        workspace_id=workspace_id,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_desc=sort_desc,
        memory_type=memory_type,
        source=source,
        tags=tags,
        archived=archived,
    )
    
    total_pages = (total + page_size - 1) // page_size
    return MemoryListResponse(
        items=memories,  # type: ignore
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{memory_id}", response_model=MemoryResponse)
def get_memory(
    workspace_id: uuid.UUID,
    memory_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> MemoryResponse:
    get_membership(db, workspace_id, current_user.id)
    service = MemoryService(db)
    return service.get_memory(workspace_id, memory_id)


@router.patch("/{memory_id}", response_model=MemoryResponse)
def update_memory(
    workspace_id: uuid.UUID,
    memory_id: uuid.UUID,
    payload: MemoryUpdate,
    current_user: CurrentUser,
    db: DbSession,
) -> MemoryResponse:
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role == WorkspaceRole.VIEWER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers have read-only access to this workspace",
        )
    service = MemoryService(db)
    return service.update_memory(
        workspace_id=workspace_id,
        memory_id=memory_id,
        payload=payload,
    )


@router.delete("/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_memory(
    workspace_id: uuid.UUID,
    memory_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> None:
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role == WorkspaceRole.VIEWER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers have read-only access to this workspace",
        )
    service = MemoryService(db)
    service.delete_memory(workspace_id, memory_id)


@router.post("/{memory_id}/archive", response_model=MemoryResponse)
def archive_memory(
    workspace_id: uuid.UUID,
    memory_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> MemoryResponse:
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role == WorkspaceRole.VIEWER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers have read-only access to this workspace",
        )
    service = MemoryService(db)
    return service.archive_memory(workspace_id, memory_id)


@router.post("/{memory_id}/restore", response_model=MemoryResponse)
def restore_memory(
    workspace_id: uuid.UUID,
    memory_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
) -> MemoryResponse:
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role == WorkspaceRole.VIEWER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers have read-only access to this workspace",
        )
    service = MemoryService(db)
    return service.restore_memory(workspace_id, memory_id)


@router.post("/search", response_model=list[MemoryResponse])
def search_memories(
    workspace_id: uuid.UUID,
    payload: MemorySearchRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> list[MemoryResponse]:
    get_membership(db, workspace_id, current_user.id)
    service = MemoryService(db)
    return service.search_memories(  # type: ignore
        workspace_id=workspace_id,
        search_query=payload.query,
        limit=payload.limit,
        memory_type=payload.memory_type,
        tags=payload.tags,
    )