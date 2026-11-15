import uuid
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, Query, UploadFile, status

from app.api.workspaces import get_membership
from app.dependencies.auth import CurrentUser, DbSession
from app.models.workspace import WorkspaceRole
from app.schemas.ai import (
    ChunkDetailResponse,
    ChunkResponse,
    FileUploadResponse,
    RebuildEmbeddingsResponse,
    SearchMemoryResult,
    SemanticSearchRequest,
    TextUploadRequest,
)
from app.services.ai_memory_service import AIMemoryService

router = APIRouter(
    prefix="/workspaces/{workspace_id}/ai",
    tags=["AI Memory Processing"],
)

@router.post("/upload", response_model=FileUploadResponse, status_code=status.HTTP_202_ACCEPTED)
def upload_file(
    workspace_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser,
    db: DbSession,
    file: UploadFile = File(...)
):
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role == WorkspaceRole.VIEWER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers have read-only access to this workspace",
        )
    service = AIMemoryService(db)
    return service.process_file_upload(
        workspace_id=workspace_id,
        user_id=current_user.id,
        file=file,
        background_tasks=background_tasks
    )

@router.post("/upload/text", response_model=FileUploadResponse, status_code=status.HTTP_202_ACCEPTED)
def upload_text(
    workspace_id: uuid.UUID,
    request: TextUploadRequest,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser,
    db: DbSession
):
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role == WorkspaceRole.VIEWER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers have read-only access to this workspace",
        )
    service = AIMemoryService(db)
    return service.process_text_upload(
        workspace_id=workspace_id,
        user_id=current_user.id,
        request=request,
        background_tasks=background_tasks
    )

@router.post("/embeddings/rebuild", response_model=RebuildEmbeddingsResponse, status_code=status.HTTP_202_ACCEPTED)
def rebuild_embeddings(
    workspace_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser,
    db: DbSession
):
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role == WorkspaceRole.VIEWER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers have read-only access to this workspace",
        )
    service = AIMemoryService(db)
    return service.rebuild_embeddings(
        workspace_id=workspace_id,
        background_tasks=background_tasks
    )

@router.post("/semantic-search", response_model=List[SearchMemoryResult])
def semantic_search(
    workspace_id: uuid.UUID,
    request: SemanticSearchRequest,
    current_user: CurrentUser,
    db: DbSession
):
    get_membership(db, workspace_id, current_user.id)
    service = AIMemoryService(db)
    return service.semantic_search(
        workspace_id=workspace_id,
        request=request
    )

@router.get("/chunks", response_model=List[ChunkResponse])
def list_chunks(
    workspace_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
    memory_id: Optional[uuid.UUID] = None,
    limit: int = Query(100, ge=1, le=1000)
):
    get_membership(db, workspace_id, current_user.id)
    service = AIMemoryService(db)
    return service.list_chunks(
        workspace_id=workspace_id,
        memory_id=memory_id,
        limit=limit
    )

@router.get("/chunks/{chunk_id}", response_model=ChunkDetailResponse)
def get_chunk_detail(
    workspace_id: uuid.UUID,
    chunk_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession
):
    get_membership(db, workspace_id, current_user.id)
    service = AIMemoryService(db)
    detail = service.get_chunk_detail(
        workspace_id=workspace_id,
        chunk_id=chunk_id
    )
    if not detail:
        raise HTTPException(status_code=404, detail="Chunk not found")
    return detail

@router.delete("/chunks/{chunk_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chunk(
    workspace_id: uuid.UUID,
    chunk_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession
):
    membership = get_membership(db, workspace_id, current_user.id)
    if membership.role == WorkspaceRole.VIEWER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers have read-only access to this workspace",
        )
    service = AIMemoryService(db)
    success = service.delete_chunk(
        workspace_id=workspace_id,
        chunk_id=chunk_id
    )
    if not success:
        raise HTTPException(status_code=404, detail="Chunk not found")
