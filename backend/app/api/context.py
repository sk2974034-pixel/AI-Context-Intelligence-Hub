import uuid
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.workspaces import get_membership
from app.dependencies.auth import CurrentUser, DbSession
from app.schemas.memory import SemanticSearchResponse, MemorySearchRequest
from app.schemas.upload import UploadResponse, TextUploadRequest
from app.services.context_service import ContextService
from app.models.chunk import Chunk

router = APIRouter(
    prefix="/workspaces/{workspace_id}/context",
    tags=["Context Engine"],
)

@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_202_ACCEPTED)
def upload_file(
    workspace_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser,
    db: DbSession,
    file: UploadFile = File(...)
):
    get_membership(db, workspace_id, current_user.id)
    service = ContextService(db)
    return service.process_file_upload(
        workspace_id=workspace_id,
        user_id=current_user.id,
        file=file,
        background_tasks=background_tasks
    )

@router.post("/upload/text", response_model=UploadResponse, status_code=status.HTTP_202_ACCEPTED)
def upload_text(
    workspace_id: uuid.UUID,
    request: TextUploadRequest,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser,
    db: DbSession
):
    get_membership(db, workspace_id, current_user.id)
    service = ContextService(db)
    return service.process_text_upload(
        workspace_id=workspace_id,
        user_id=current_user.id,
        request=request,
        background_tasks=background_tasks
    )

@router.post("/semantic-search", response_model=List[SemanticSearchResponse])
def semantic_search(
    workspace_id: uuid.UUID,
    request: MemorySearchRequest,
    current_user: CurrentUser,
    db: DbSession
):
    get_membership(db, workspace_id, current_user.id)
    service = ContextService(db)
    return service.semantic_search(
        workspace_id=workspace_id,
        query=request.query,
        limit=request.limit,
        score_threshold=0.3
    )

@router.get("/chunks")
def list_chunks(
    workspace_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession,
    memory_id: Optional[uuid.UUID] = None,
    limit: int = Query(100, le=1000)
):
    get_membership(db, workspace_id, current_user.id)
    query = db.query(Chunk).filter(Chunk.workspace_id == workspace_id)
    if memory_id:
        query = query.filter(Chunk.memory_id == memory_id)
    chunks = query.limit(limit).all()
    return chunks

@router.delete("/chunks/{chunk_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chunk(
    workspace_id: uuid.UUID,
    chunk_id: uuid.UUID,
    current_user: CurrentUser,
    db: DbSession
):
    get_membership(db, workspace_id, current_user.id)
    service = ContextService(db)
    success = service.delete_chunk(workspace_id=workspace_id, chunk_id=chunk_id)
    if not success:
        raise HTTPException(status_code=404, detail="Chunk not found")