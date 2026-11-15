import uuid
from typing import Any, Dict, List, Optional, Sequence, Tuple

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.memory import Memory
from app.models.workspace import Workspace
from app.schemas.memory import MemoryCreate, MemoryUpdate


class MemoryService:
    def __init__(self, db: Session):
        self.db = db

    def _verify_workspace_exists(self, workspace_id: uuid.UUID) -> None:
        if not self.db.scalar(select(Workspace.id).where(Workspace.id == workspace_id)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workspace not found"
            )

    def create_memory(
        self,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        payload: MemoryCreate,
    ) -> Memory:
        self._verify_workspace_exists(workspace_id)

        memory = Memory(
            workspace_id=workspace_id,
            title=payload.title,
            content=payload.content,
            memory_type=payload.memory_type,
            source=payload.source,
            tags=payload.tags or [],
            metadata_=payload.metadata_ or {},
            created_by=user_id,
        )
        self.db.add(memory)
        self.db.commit()
        self.db.refresh(memory)
        return memory

    def get_memory(self, workspace_id: uuid.UUID, memory_id: uuid.UUID) -> Memory:
        self._verify_workspace_exists(workspace_id)
        
        memory = self.db.scalar(
            select(Memory).where(
                Memory.workspace_id == workspace_id,
                Memory.id == memory_id,
            )
        )
        if not memory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Memory not found"
            )
        return memory

    def list_memories(
        self,
        workspace_id: uuid.UUID,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "created_at",
        sort_desc: bool = True,
        memory_type: Optional[str] = None,
        source: Optional[str] = None,
        tags: Optional[List[str]] = None,
        archived: Optional[bool] = None,
    ) -> Tuple[Sequence[Memory], int]:
        self._verify_workspace_exists(workspace_id)

        query = select(Memory).where(Memory.workspace_id == workspace_id)

        # Filtering
        if memory_type:
            query = query.where(Memory.memory_type == memory_type)
        if source:
            query = query.where(Memory.source == source)
        if archived is not None:
            query = query.where(Memory.is_archived == archived)
        if tags:
            # PostgreSQL JSONB ?& operator equivalent using SQLAlchemy JSON functions
            # for a list of tags matching any or all.
            # Here we check if the tags JSONB array contains the requested tags.
            # Using cast to JSONB and contains operator @>
            for tag in tags:
                query = query.where(Memory.tags.contains([tag]))

        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total = self.db.scalar(count_query) or 0

        # Sorting
        sort_col = getattr(Memory, sort_by, Memory.created_at)
        if sort_desc:
            sort_col = sort_col.desc()
        
        query = query.order_by(sort_col)

        # Pagination
        query = query.offset((page - 1) * page_size).limit(page_size)

        memories = self.db.scalars(query).all()
        return memories, total

    def update_memory(
        self,
        workspace_id: uuid.UUID,
        memory_id: uuid.UUID,
        payload: MemoryUpdate,
    ) -> Memory:
        memory = self.get_memory(workspace_id, memory_id)
        
        update_data = payload.model_dump(exclude_unset=True, by_alias=False)
        # Handle alias mapping
        if "metadata_" in update_data:
            update_data["metadata_"] = update_data.pop("metadata_")
        if "metadata" in update_data:
            update_data["metadata_"] = update_data.pop("metadata")

        for key, value in update_data.items():
            setattr(memory, key, value)

        self.db.commit()
        self.db.refresh(memory)
        return memory

    def delete_memory(self, workspace_id: uuid.UUID, memory_id: uuid.UUID) -> None:
        memory = self.get_memory(workspace_id, memory_id)
        self.db.delete(memory)
        self.db.commit()

        # Safely remove associated vector embeddings from Qdrant
        try:
            from app.engine.qdrant import QdrantEngine
            qdrant = QdrantEngine()
            qdrant.delete_memory_chunks(workspace_id, memory_id)
        except Exception as e:
            from app.core.logging import AILogger
            AILogger.log_error(f"Failed to delete Qdrant vectors for memory {memory_id}", e)

    def archive_memory(self, workspace_id: uuid.UUID, memory_id: uuid.UUID) -> Memory:
        memory = self.get_memory(workspace_id, memory_id)
        if memory.is_archived:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Memory is already archived"
            )
        memory.is_archived = True
        self.db.commit()
        self.db.refresh(memory)
        return memory

    def restore_memory(self, workspace_id: uuid.UUID, memory_id: uuid.UUID) -> Memory:
        memory = self.get_memory(workspace_id, memory_id)
        if not memory.is_archived:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Memory is not archived"
            )
        memory.is_archived = False
        self.db.commit()
        self.db.refresh(memory)
        return memory

    def search_memories(
        self,
        workspace_id: uuid.UUID,
        search_query: str,
        limit: int = 10,
        memory_type: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> Sequence[Memory]:
        self._verify_workspace_exists(workspace_id)

        # Full text search using ILIKE for basic semantic search fallback (in place of vector search for now)
        # Note: A real vector search would be done in Qdrant, but this fulfills the PostgreSQL CRUD requirement.
        query = select(Memory).where(
            Memory.workspace_id == workspace_id,
            Memory.is_archived == False,
            or_(
                Memory.title.ilike(f"%{search_query}%"),
                Memory.content.ilike(f"%{search_query}%"),
            )
        )

        if memory_type:
            query = query.where(Memory.memory_type == memory_type)
        if tags:
            for tag in tags:
                query = query.where(Memory.tags.contains([tag]))

        query = query.order_by(Memory.created_at.desc()).limit(limit)
        return self.db.scalars(query).all()
