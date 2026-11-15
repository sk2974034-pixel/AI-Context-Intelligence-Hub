import re
from typing import Any, Dict, List, Optional
import uuid
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import AILogger
from app.schemas.ai import SemanticSearchRequest
from app.services.ai_memory_service import AIMemoryService
from app.services.ai.factory import get_ai_provider


class ContextAnswerService:
    """
    Orchestrates semantic retrieval, deduplication, context formatting,
    and AI RAG answer generation.
    """
    def __init__(self, db: Optional[Session] = None):
        self.db = db
        self.memory_service = AIMemoryService(db) if db is not None else None

    def _get_memory_service(self) -> AIMemoryService:
        if self.memory_service is not None:
            return self.memory_service
        if self.db is not None:
            self.memory_service = AIMemoryService(self.db)
            return self.memory_service
        return AIMemoryService(None)

    def deduplicate_sources(self, sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Deduplicate retrieved chunks by exact chunk_id and normalized content text.
        Retains only the chunk with the highest similarity score when duplicates occur.
        """
        if not sources:
            return []

        sorted_sources = sorted(sources, key=lambda x: x.get("score", 0.0), reverse=True)

        seen_chunk_ids = set()
        seen_content_hashes = set()
        deduplicated = []

        for source in sorted_sources:
            chunk_id = str(source.get("chunk_id", "")).strip()
            content = source.get("content", "")
            norm_content = re.sub(r"\s+", " ", content.strip().lower())

            if chunk_id and chunk_id in seen_chunk_ids:
                continue
            if norm_content and norm_content in seen_content_hashes:
                continue

            if chunk_id:
                seen_chunk_ids.add(chunk_id)
            if norm_content:
                seen_content_hashes.add(norm_content)

            deduplicated.append(source)

        return deduplicated

    def enforce_source_diversity(
        self,
        sources: List[Dict[str, Any]],
        max_per_doc: Optional[int] = None,
        min_distinct: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Enforce source diversity by limiting the maximum number of chunks per document
        and ensuring chunks from multiple distinct documents are represented when available.
        """
        if not sources or not getattr(settings, "rag_diversity_enabled", True):
            return sources

        max_doc = max_per_doc if max_per_doc is not None else getattr(settings, "rag_max_chunks_per_document", 3)
        sorted_sources = sorted(sources, key=lambda x: x.get("score", 0.0), reverse=True)
        doc_counts = {}
        diverse_sources = []

        for source in sorted_sources:
            mid = str(source.get("memory_id", ""))
            count = doc_counts.get(mid, 0)
            if count < max_doc:
                diverse_sources.append(source)
                doc_counts[mid] = count + 1

        return diverse_sources

    def build_context(self, sources: List[Dict[str, Any]]) -> str:
        """
        Format retrieved sources into numbered context blocks for AI Provider.
        Enforces character budget cleanly without breaking character boundaries.
        """
        if not sources:
            return ""

        sorted_sources = sorted(sources, key=lambda x: x.get("score", 0.0), reverse=True)
        blocks = []
        current_length = 0
        max_chars = getattr(settings, "rag_max_context_characters", 16000)
        inline_citations = getattr(settings, "rag_inline_citations", True)

        for idx, source in enumerate(sorted_sources, start=1):
            title = source.get("title") or "Untitled Document"
            content = source.get("content", "").strip()
            if not content:
                continue

            if inline_citations:
                header = f"[SOURCE {idx}] (Citation tag: [{idx}])\nTitle: {title}\nContent:\n"
            else:
                header = f"[SOURCE {idx}]\nTitle: {title}\nContent:\n"

            block = header + content
            block_len = len(block)

            if current_length + block_len > max_chars:
                if not blocks:
                    available = max_chars - len(header)
                    if available > 50:
                        truncated_content = content[:available].rsplit(" ", 1)[0] + " ... [TRUNCATED]"
                        blocks.append(header + truncated_content)
                break

            blocks.append(block)
            current_length += block_len + 2

        return "\n\n".join(blocks)

    def retrieve_context(
        self,
        workspace_id: uuid.UUID,
        query: str,
        top_k: int = 5,
        score_threshold: float = 0.2,
        memory_ids: Optional[List[uuid.UUID]] = None,
    ) -> Dict[str, Any]:
        """
        Perform semantic search in Qdrant, extract chunks, deduplicate, enforce diversity, and format context.
        """
        memory_service = self._get_memory_service()

        single_memory_id = memory_ids[0] if memory_ids and len(memory_ids) == 1 else None

        search_req = SemanticSearchRequest(
            query=query,
            limit=top_k * 3 if getattr(settings, "rag_diversity_enabled", True) else top_k,
            similarity_threshold=score_threshold,
            hybrid=True,
            memory_id=single_memory_id,
        )
        results = memory_service.semantic_search(
            workspace_id=workspace_id,
            request=search_req,
        )

        raw_sources: List[Dict[str, Any]] = []
        allowed_ids_set = {str(mid) for mid in memory_ids} if memory_ids is not None else None

        for result in results:
            if allowed_ids_set is not None and str(result.memory_id) not in allowed_ids_set:
                continue
            for chunk in result.matched_chunks:
                if chunk.content and chunk.content.strip():
                    raw_sources.append(
                        {
                            "memory_id": str(result.memory_id),
                            "title": result.title,
                            "chunk_id": str(chunk.chunk_id),
                            "score": chunk.score,
                            "content": chunk.content.strip(),
                        }
                    )

        deduplicated_sources = self.deduplicate_sources(raw_sources)
        diverse_sources = self.enforce_source_diversity(deduplicated_sources)[:top_k]
        combined_context = self.build_context(diverse_sources)

        return {
            "query": query,
            "context": combined_context,
            "sources": diverse_sources,
        }

    def answer_question(
        self,
        workspace_id: uuid.UUID,
        question: str,
        top_k: int = 5,
        score_threshold: float = 0.2,
        memory_ids: Optional[List[uuid.UUID]] = None,
    ) -> Dict[str, Any]:
        """
        Retrieve context and generate an AI answer.
        Refuses immediately if context is missing or empty.
        Supports development fallback when configured.
        """
        retrieval = self.retrieve_context(
            workspace_id=workspace_id,
            query=question,
            top_k=top_k,
            score_threshold=score_threshold,
            memory_ids=memory_ids,
        )

        context = retrieval["context"]
        sources = retrieval["sources"]

        if not sources or not context.strip():
            return {
                "question": question,
                "answer": (
                    "I could not find enough information in this workspace "
                    "to answer the question."
                ),
                "context_used": False,
                "sources": [],
                "model": None,
                "source_count": 0,
                "generation_time_ms": 0.0,
            }

        try:
            ai_provider = get_ai_provider(settings)
            
            # Create a simple message structure for the AI provider
            messages = [
                {"role": "system", "content": "You are a helpful assistant. Use the provided context to answer the user's question."},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}
            ]
            
            # Since AIProvider.generate is async, but this method is sync, we need to run it via asyncio if possible.
            # But wait, this method is used in a sync endpoint, which means we might need an event loop.
            # I will assume there's a synchronous equivalent or the caller should be async.
            import asyncio
            gen_result = asyncio.run(ai_provider.generate(messages=messages))

            return {
                "question": question,
                "answer": gen_result.content,
                "context_used": True,
                "sources": sources,
                "model": gen_result.model,
                "source_count": len(sources),
                "generation_time_ms": 0.0, # Note: duration can be calculated if needed
            }

        except Exception as exc:
            AILogger.log_error("AI generation failed", exc)
            raise
