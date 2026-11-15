import importlib
import logging
import uuid
from typing import Any, Dict, List, Optional
from qdrant_client import QdrantClient, models as rest_models

try:
    UnexpectedResponse: Any = getattr(
        importlib.import_module("qdrant_client.http.exceptions"), "UnexpectedResponse", Exception
    )
except Exception:
    class UnexpectedResponse(Exception):  # type: ignore[no-redef]
        pass

from app.core.config import settings
from app.core.logging import AILogger

logger = logging.getLogger(__name__)

class QdrantSearchResult(dict):
    """Hybrid return object supporting both attribute access (Pydantic style) and dict indexing."""
    def __init__(self, chunk_id: str, score: float, content: str, payload: dict):
        super().__init__({
            "chunk_id": chunk_id,
            "id": chunk_id,
            "score": score,
            "similarity": score,
            "content": content,
            "text": content,
            "payload": payload
        })
        self.chunk_id = uuid.UUID(chunk_id) if "-" in str(chunk_id) and len(str(chunk_id)) == 36 else chunk_id
        self.id = self.chunk_id
        self.score = score
        self.similarity = score
        self.content = content
        self.text = content
        self.payload = payload
        self.highlighted_text = None

    def __getattr__(self, key):
        if key in self:
            return self[key]
        raise AttributeError(f"'QdrantSearchResult' object has no attribute '{key}'")


class QdrantEngine:
    _instance = None
    _collection_initialized: bool = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(QdrantEngine, cls).__new__(cls)
            cls._instance._init_client()
        return cls._instance

    def _init_client(self) -> None:
        init_kwargs = {
            "url": settings.qdrant_url or "http://localhost:6333",
            "timeout": 30.0,
        }

        if settings.qdrant_api_key:
            init_kwargs["api_key"] = settings.qdrant_api_key

        self.client = QdrantClient(**init_kwargs)
        self.collection_name = settings.qdrant_collection_name
        self.vector_size = settings.qdrant_vector_size

        self._ensure_collection()

    def _ensure_collection(self) -> None:
        """
        Create the Qdrant collection when it does not exist and ensure all
        payload fields used in filters have indexes. Cached once initialized.
        """
        if self._collection_initialized:
            return

        try:
            self.client.get_collection(
                collection_name=self.collection_name
            )
        except Exception:
            try:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=rest_models.VectorParams(
                        size=self.vector_size,
                        distance=rest_models.Distance.COSINE,
                    ),
                )
            except Exception as exc:
                AILogger.log_error(
                    "Failed to create Qdrant collection",
                    exc,
                )
                raise

        # Create indexes even when the collection already exists.
        self._ensure_payload_indexes()
        self._collection_initialized = True

    def _ensure_payload_indexes(self) -> None:
        """
        Create payload indexes for every field used by Qdrant filters.

        Existing points do not need to be uploaded again merely to create
        these indexes.
        """
        payload_indexes = {
            "workspace_id": rest_models.PayloadSchemaType.UUID,
            "memory_id": rest_models.PayloadSchemaType.UUID,
            "chunk_id": rest_models.PayloadSchemaType.UUID,
            "tags": rest_models.PayloadSchemaType.KEYWORD,
        }

        for field_name, field_schema in payload_indexes.items():
            try:
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name=field_name,
                    field_schema=field_schema,
                    wait=False,
                )
            except UnexpectedResponse as exc:
                error_text = str(exc).lower()
                if "already exists" in error_text or "already indexed" in error_text:
                    continue
                logger.warning("Payload index creation notice: %s", exc)
            except Exception as exc:
                error_text = str(exc).lower()
                if "already exists" in error_text or "already indexed" in error_text:
                    continue
                logger.warning("Payload index creation notice: %s", exc)

    def upsert_chunks(self, *args, **kwargs):
        """
        Universal upsert handling both positional signatures:
        1. (workspace_id, memory_id, chunk_ids, embeddings, payloads)
        2. (memory_id, workspace_id, chunks, vectors, chunk_ids)
        """
        workspace_id = kwargs.get("workspace_id")
        memory_id = kwargs.get("memory_id")
        chunk_ids = kwargs.get("chunk_ids")
        embeddings = kwargs.get("embeddings") or kwargs.get("vectors")
        payloads = kwargs.get("payloads")
        chunks = kwargs.get("chunks")

        if args:
            if len(args) >= 5:
                arg4 = args[4]
                if isinstance(arg4, list) and len(arg4) > 0 and isinstance(arg4[0], dict):
                    workspace_id, memory_id, chunk_ids, embeddings, payloads = args[:5]
                elif isinstance(arg4, list) and len(arg4) == 0:
                    workspace_id, memory_id, chunk_ids, embeddings, payloads = args[:5]
                else:
                    memory_id, workspace_id, chunks, embeddings, chunk_ids = args[:5]
            elif len(args) == 4:
                workspace_id, memory_id, chunk_ids, embeddings = args[:4]

        if not chunk_ids or not embeddings:
            return

        if not payloads and chunks:
            payloads = []
            for i, chunk_text in enumerate(chunks):
                payloads.append({
                    "memory_id": str(memory_id),
                    "workspace_id": str(workspace_id),
                    "chunk_index": i,
                    "content": chunk_text,
                    "text": chunk_text
                })

        points = []
        for c_id, emb, payload in zip(chunk_ids, embeddings, payloads or [{}] * len(chunk_ids)):
            p = dict(payload)
            p["workspace_id"] = str(workspace_id)
            p["memory_id"] = str(memory_id)
            p["chunk_id"] = str(c_id)
            if "content" in p and "text" not in p:
                p["text"] = p["content"]
            elif "text" in p and "content" not in p:
                p["content"] = p["text"]

            points.append(
                rest_models.PointStruct(
                    id=str(c_id),
                    vector=emb,
                    payload=p
                )
            )

        self._ensure_collection()
        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

    def delete_memory_chunks(self, workspace_id: Any, memory_id: Optional[Any] = None):
        """
        Deletes chunks for a memory. Accepts (workspace_id, memory_id) or just (memory_id).
        """
        if memory_id is None:
            memory_id = workspace_id
            workspace_id = None

        must_conditions = [
            rest_models.FieldCondition(
                key="memory_id",
                match=rest_models.MatchValue(value=str(memory_id))
            )
        ]
        if workspace_id:
            must_conditions.append(
                rest_models.FieldCondition(
                    key="workspace_id",
                    match=rest_models.MatchValue(value=str(workspace_id))
                )
            )

        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=rest_models.FilterSelector(
                    filter=rest_models.Filter(must=must_conditions)
                )
            )
        except Exception as exc:
            logger.warning("Failed to delete memory chunks from Qdrant: %s", exc)

    def delete_workspace_chunks(self, workspace_id: uuid.UUID):
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=rest_models.FilterSelector(
                    filter=rest_models.Filter(
                        must=[
                            rest_models.FieldCondition(
                                key="workspace_id",
                                match=rest_models.MatchValue(value=str(workspace_id))
                            )
                        ]
                    )
                )
            )
        except Exception as exc:
            logger.warning("Failed to delete workspace chunks from Qdrant: %s", exc)

    def delete_chunk_by_id(self, workspace_id: uuid.UUID, chunk_id: str):
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=rest_models.FilterSelector(
                    filter=rest_models.Filter(
                        must=[
                            rest_models.FieldCondition(
                                key="workspace_id",
                                match=rest_models.MatchValue(value=str(workspace_id))
                            ),
                            rest_models.FieldCondition(
                                key="chunk_id",
                                match=rest_models.MatchValue(value=str(chunk_id))
                            )
                        ]
                    )
                )
            )
        except Exception as exc:
            logger.warning("Failed to delete chunk from Qdrant: %s", exc)

    def get_chunk_by_id(self, workspace_id: uuid.UUID, chunk_id: str) -> Optional[Dict[str, Any]]:
        try:
            results = self.client.scroll(
                collection_name=self.collection_name,
                scroll_filter=rest_models.Filter(
                    must=[
                        rest_models.FieldCondition(
                            key="workspace_id",
                            match=rest_models.MatchValue(value=str(workspace_id))
                        ),
                        rest_models.FieldCondition(
                            key="chunk_id",
                            match=rest_models.MatchValue(value=str(chunk_id))
                        )
                    ]
                ),
                limit=1
            )
            points, _ = results
            if points:
                p = points[0]
                return {
                    "id": p.id,
                    "payload": p.payload,
                    "vector": p.vector
                }
        except Exception as exc:
            logger.warning("Failed to scroll chunk by id: %s", exc)
        return None

    def search(
        self,
        workspace_id: uuid.UUID,
        query_vector: List[float],
        limit: int = 10,
        score_threshold: float = 0.3,
        memory_id: Optional[uuid.UUID] = None,
        tags: Optional[List[str]] = None,
    ) -> List[QdrantSearchResult]:
        """
        Search Qdrant for semantically similar chunks.

        Results are restricted to the requested workspace and can optionally
        be filtered by memory ID and tags.
        """
        if not workspace_id or not query_vector:
            return []

        if hasattr(query_vector, "tolist"):
            query_vector = query_vector.tolist()

        limit = max(1, int(limit or 10))
        score_threshold = float(score_threshold) if score_threshold is not None else 0.0

        self._ensure_collection()

        must_conditions = [
            rest_models.FieldCondition(
                key="workspace_id",
                match=rest_models.MatchValue(value=str(workspace_id)),
            )
        ]

        if memory_id is not None:
            must_conditions.append(
                rest_models.FieldCondition(
                    key="memory_id",
                    match=rest_models.MatchValue(value=str(memory_id)),
                )
            )

        if tags:
            for tag in tags:
                must_conditions.append(
                    rest_models.FieldCondition(
                        key="tags",
                        match=rest_models.MatchValue(value=str(tag)),
                    )
                )

        query_filter = rest_models.Filter(must=must_conditions)

        try:
            response = self.client.query_points(
                collection_name=self.collection_name,
                query=query_vector,
                query_filter=query_filter,
                limit=limit,
                score_threshold=score_threshold,
                with_payload=True,
                with_vectors=False,
            )
        except Exception:
            try:
                response = self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    query_filter=query_filter,
                    limit=limit,
                    score_threshold=score_threshold,
                    with_payload=True,
                    with_vectors=False,
                )
            except Exception as exc:
                AILogger.log_error(
                    "Qdrant semantic search failed",
                    exc,
                )
                raise

        formatted: List[QdrantSearchResult] = []
        points = getattr(response, "points", response) or []

        for point in points:
            payload = getattr(point, "payload", None) or (point.get("payload") if isinstance(point, dict) else {}) or {}
            content = payload.get("content") or payload.get("text") or ""
            score = getattr(point, "score", None) or (point.get("score") if isinstance(point, dict) else 0.0) or 0.0
            point_id = getattr(point, "id", None) or (point.get("id") if isinstance(point, dict) else "")

            formatted.append(
                QdrantSearchResult(
                    chunk_id=str(point_id),
                    score=float(score),
                    content=str(content),
                    payload=payload,
                )
            )

        return formatted
