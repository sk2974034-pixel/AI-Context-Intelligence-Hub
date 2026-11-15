import io
import re
import time
import uuid
from typing import Any, Dict, List, Optional

from fastapi import BackgroundTasks, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import AILogger
from app.engine.document_parser import DocumentParser
from app.engine.embeddings import EmbeddingEngine
from app.engine.qdrant import QdrantEngine, QdrantSearchResult
from app.models.chunk import Chunk
from app.models.memory import Memory
from app.schemas.ai import (
    ChunkDetailResponse,
    ChunkResponse,
    FileUploadResponse,
    RebuildEmbeddingsResponse,
    SearchMemoryResult,
    SearchResultChunk,
    SemanticSearchRequest,
    TextUploadRequest,
)
from app.schemas.memory import SemanticSearchResponse
from app.tasks.embeddings import process_memory_embeddings

class AIMemoryService:
    def __init__(self, db: Session):
        self.db = db
        self.qdrant = QdrantEngine()

    def process_file_upload(
        self,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        file: UploadFile,
        background_tasks: BackgroundTasks
    ) -> FileUploadResponse:
        start_time = time.perf_counter()
        try:
            content = file.file.read()
            if len(content) > settings.max_upload_size_bytes:
                raise HTTPException(status_code=400, detail="File too large")
                
            text = DocumentParser.extract_text(io.BytesIO(content), file.filename or "unknown", file.content_type)
            if not text:
                raise HTTPException(status_code=400, detail="Could not extract text from file")
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error parsing file: {str(e)}")

        memory_id = uuid.uuid4()
        memory = Memory(
            id=memory_id,
            workspace_id=workspace_id,
            title=file.filename or "Untitled Upload",
            content=text[:1000] + ("..." if len(text) > 1000 else ""),
            memory_type="document",
            source="upload",
            tags=[(file.content_type.split('/')[-1] if file.content_type else "unknown")],
            file_path=file.filename,
            embedding_status="processing",
            created_by=user_id,
        )
        self.db.add(memory)
        self.db.commit()

        background_tasks.add_task(
            process_memory_embeddings,
            db=None,
            memory_id=memory_id,
            workspace_id=workspace_id,
            text=text,
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )

        estimated_chunks = max(1, len(text) // max(1, (settings.chunk_size - settings.chunk_overlap)))
        AILogger.log_upload(file.filename or "unknown", len(content), file.content_type or "unknown", str(memory_id), str(user_id))

        return FileUploadResponse(
            memory_id=memory_id,
            filename=file.filename or "unknown",
            content_type=file.content_type or "unknown",
            size_bytes=len(content),
            chunks_created=estimated_chunks,
            chunk_count=estimated_chunks,
            embedding_status="processing"
        )

    def process_text_upload(
        self,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        request: TextUploadRequest,
        background_tasks: BackgroundTasks
    ) -> FileUploadResponse:
        text_body = request.content or request.text or ""
        if not text_body:
            raise HTTPException(status_code=400, detail="No content provided")

        memory_id = uuid.uuid4()
        memory = Memory(
            id=memory_id,
            workspace_id=workspace_id,
            title=request.title,
            content=text_body[:1000] + ("..." if len(text_body) > 1000 else ""),
            memory_type="text",
            source=request.source,
            tags=request.tags or [],
            metadata_=request.metadata_ or {},
            embedding_status="processing",
            created_by=user_id,
        )
        self.db.add(memory)
        self.db.commit()

        background_tasks.add_task(
            process_memory_embeddings,
            db=None,
            memory_id=memory_id,
            workspace_id=workspace_id,
            text=text_body,
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )

        estimated_chunks = max(1, len(text_body) // max(1, (settings.chunk_size - settings.chunk_overlap)))
        size_bytes = len(text_body.encode("utf-8"))
        AILogger.log_upload(request.title, size_bytes, "text/plain", str(memory_id), str(user_id))

        return FileUploadResponse(
            memory_id=memory_id,
            filename=request.title,
            content_type="text/plain",
            size_bytes=size_bytes,
            chunks_created=estimated_chunks,
            chunk_count=estimated_chunks,
            embedding_status="processing"
        )

    def rebuild_embeddings(
        self,
        workspace_id: uuid.UUID,
        background_tasks: BackgroundTasks
    ) -> RebuildEmbeddingsResponse:
        memories = self.db.query(Memory).filter(
            Memory.workspace_id == workspace_id,
            Memory.is_archived == False
        ).all()

        queued_ids = []
        for mem in memories:
            mem.embedding_status = "processing"
            queued_ids.append(mem.id)
            background_tasks.add_task(
                process_memory_embeddings,
                db=None,
                memory_id=mem.id,
                workspace_id=workspace_id,
                text=mem.content,
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap
            )

        self.db.commit()
        return RebuildEmbeddingsResponse(
            message=f"Queued embedding rebuild for {len(queued_ids)} memories.",
            queued_count=len(queued_ids),
            memory_ids=queued_ids
        )

    def semantic_search(
        self,
        workspace_id: uuid.UUID,
        request: SemanticSearchRequest
    ) -> List[SearchMemoryResult]:
        start_time = time.perf_counter()
        query_vector = EmbeddingEngine.generate_embedding(request.query)

        matches = self.qdrant.search(
            workspace_id=workspace_id,
            query_vector=query_vector,
            limit=request.limit * 3,  # Fetch extra for memory grouping
            score_threshold=request.similarity_threshold,
            memory_id=request.memory_id,
            tags=request.tags
        )

        query_terms = [w.lower() for w in re.findall(r'\b\w{3,}\b', request.query)]
        boosted_count = 0

        # Apply hybrid boosting and highlighting
        for m in matches:
            content_lower = m.content.lower()
            term_matches = sum(1 for t in query_terms if t in content_lower)
            if request.hybrid and term_matches > 0:
                boost = min(0.2, 0.05 * term_matches)
                m.score = min(1.0, m.score + boost)
                m.similarity = m.score
                boosted_count += 1

            # Highlight snippet
            m.highlighted_text = self._generate_highlight_snippet(m.content, query_terms)

        # Sort matches by potentially boosted score
        matches.sort(key=lambda x: x.score, reverse=True)

        # Group by memory
        memory_groups: Dict[uuid.UUID, List[SearchResultChunk]] = {}
        for m in matches:
            mem_id_str = m.payload.get("memory_id")
            if not mem_id_str:
                chunk = self.db.query(Chunk).filter(Chunk.id == str(m.chunk_id)).first()
                if chunk:
                    mem_id_str = str(chunk.memory_id)
            if not mem_id_str:
                continue

            try:
                mem_uuid = uuid.UUID(mem_id_str)
            except ValueError:
                continue

            if mem_uuid not in memory_groups:
                memory_groups[mem_uuid] = []

            if len(memory_groups[mem_uuid]) < request.limit:
                try:
                    c_uuid = uuid.UUID(str(m.chunk_id))
                except ValueError:
                    c_uuid = uuid.uuid4()

                memory_groups[mem_uuid].append(
                    SearchResultChunk(
                        chunk_id=c_uuid,
                        memory_id=mem_uuid,
                        content=m.content,
                        score=round(m.score, 4),
                        metadata_=m.payload,
                        highlighted_text=m.highlighted_text
                    )
                )

        # Fetch memories from DB and assemble final result
        results = []
        for mem_id, chunk_list in memory_groups.items():
            mem = self.db.query(Memory).filter(
                Memory.id == mem_id,
                Memory.workspace_id == workspace_id,
                Memory.is_archived == False
            ).first()
            if mem:
                best_score = max(c.score for c in chunk_list)
                results.append(
                    SearchMemoryResult(
                        memory_id=mem.id,
                        title=mem.title,
                        source=mem.source,
                        best_score=best_score,
                        matched_chunks=chunk_list
                    )
                )
                if len(results) >= request.limit:
                    break

        results.sort(key=lambda x: x.best_score, reverse=True)
        duration_ms = (time.perf_counter() - start_time) * 1000.0
        AILogger.log_search(str(workspace_id), len(request.query), len(results), duration_ms, boosted_count)
        return results

    def semantic_search_context(
        self,
        workspace_id: uuid.UUID,
        query: str,
        limit: int = 10,
        score_threshold: float = 0.3
    ) -> List[SemanticSearchResponse]:
        """Backward-compatible search returning SemanticSearchResponse for /context route."""
        req = SemanticSearchRequest(
            query=query,
            limit=limit,
            similarity_threshold=score_threshold,
            hybrid=False
        )
        mem_results = self.semantic_search(workspace_id, req)
        
        response = []
        for mr in mem_results:
            mem = self.db.query(Memory).filter(Memory.id == mr.memory_id).first()
            if mem:
                # Convert SearchResultChunk to dict / match format expected by SemanticSearchResponse
                matches_data = []
                for mc in mr.matched_chunks:
                    matches_data.append({
                        "chunk_id": mc.chunk_id,
                        "similarity": mc.score,
                        "content": mc.content,
                        "highlighted_text": mc.highlighted_text or mc.content[:200]
                    })
                response.append(
                    SemanticSearchResponse(
                        memory=mem,
                        similarity=mr.best_score,
                        matches=matches_data
                    )
                )
        return response

    def list_chunks(
        self,
        workspace_id: uuid.UUID,
        memory_id: Optional[uuid.UUID] = None,
        limit: int = 100
    ) -> List[ChunkResponse]:
        query = self.db.query(Chunk).filter(Chunk.workspace_id == workspace_id)
        if memory_id:
            query = query.filter(Chunk.memory_id == memory_id)
        chunks = query.order_by(Chunk.chunk_index.asc()).limit(limit).all()
        return [ChunkResponse.model_validate(c) for c in chunks]

    def get_chunk_detail(
        self,
        workspace_id: uuid.UUID,
        chunk_id: uuid.UUID
    ) -> Optional[ChunkDetailResponse]:
        chunk = self.db.query(Chunk).filter(
            Chunk.id == chunk_id,
            Chunk.workspace_id == workspace_id
        ).first()
        if not chunk:
            return None

        # Check Qdrant for vector dimensions
        vector_dims = None
        q_data = self.qdrant.get_chunk_by_id(workspace_id, str(chunk_id))
        if q_data and q_data.get("vector"):
            vec = q_data["vector"]
            vector_dims = len(vec) if isinstance(vec, list) else None

        return ChunkDetailResponse(
            id=chunk.id,
            memory_id=chunk.memory_id,
            workspace_id=chunk.workspace_id,
            chunk_index=chunk.chunk_index,
            content=chunk.content,
            metadata_=chunk.metadata_,
            created_at=chunk.created_at,
            vector_id=chunk.vector_id,
            vector_dimensions=vector_dims or settings.qdrant_vector_size
        )

    def delete_chunk(
        self,
        workspace_id: uuid.UUID,
        chunk_id: uuid.UUID
    ) -> bool:
        chunk = self.db.query(Chunk).filter(
            Chunk.id == chunk_id,
            Chunk.workspace_id == workspace_id
        ).first()
        if not chunk:
            return False

        self.db.delete(chunk)
        self.db.commit()
        
        try:
            self.qdrant.delete_chunk_by_id(workspace_id, str(chunk_id))
        except Exception as e:
            AILogger.log_error(f"Failed to delete chunk {chunk_id} from Qdrant", e)
            
        return True

    def _generate_highlight_snippet(self, text: str, terms: List[str]) -> str:
        if not terms or not text:
            return text[:200] + ("..." if len(text) > 200 else "")

        lower_text = text.lower()
        first_idx = -1
        matched_term = ""

        for term in terms:
            idx = lower_text.find(term)
            if idx != -1 and (first_idx == -1 or idx < first_idx):
                first_idx = idx
                matched_term = term

        if first_idx == -1:
            return text[:200] + ("..." if len(text) > 200 else "")

        start = max(0, first_idx - 50)
        end = min(len(text), first_idx + len(matched_term) + 150)
        snippet = text[start:end]

        if start > 0:
            snippet = "..." + snippet
        if end < len(text):
            snippet = snippet + "..."

        # Apply bold highlighting to matched words
        for term in terms:
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            snippet = pattern.sub(lambda m: f"**{m.group(0)}**", snippet)

        return snippet
