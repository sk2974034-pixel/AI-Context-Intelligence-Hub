"""
ContextService wrapper for Phase 4.

Maintains backward-compatible signatures for /context routes
while delegating actual memory search logic to AIMemoryService.
"""

import uuid
from typing import List

from sqlalchemy.orm import Session

from app.services.ai_memory_service import AIMemoryService
from app.schemas.memory import SemanticSearchResponse


class ContextService:
    def __init__(self, db: Session):
        self.memory_service = AIMemoryService(db)

    def semantic_search(
        self,
        workspace_id: uuid.UUID,
        query: str,
        limit: int = 10,
        score_threshold: float = 0.3
    ) -> List[SemanticSearchResponse]:
        return self.memory_service.semantic_search_context(
            workspace_id=workspace_id,
            query=query,
            limit=limit,
            score_threshold=score_threshold
        )

    def process_file_upload(self, workspace_id, user_id, file, background_tasks):
        return self.memory_service.process_file_upload(
            workspace_id=workspace_id,
            user_id=user_id,
            file=file,
            background_tasks=background_tasks
        )

    def process_text_upload(self, workspace_id, user_id, request, background_tasks):
        return self.memory_service.process_text_upload(
            workspace_id=workspace_id,
            user_id=user_id,
            request=request,
            background_tasks=background_tasks
        )

    def delete_chunk(self, workspace_id, chunk_id):
        return self.memory_service.delete_chunk(
            workspace_id=workspace_id,
            chunk_id=chunk_id
        )


__all__ = ["ContextService"]