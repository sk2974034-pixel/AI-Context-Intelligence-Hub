import logging
import uuid
import time
from typing import List, Optional

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.engine.chunking import ChunkingEngine
from app.engine.embeddings import EmbeddingEngine
from app.engine.qdrant import QdrantEngine
from app.models.chunk import Chunk
from app.models.memory import Memory
from app.core.logging import AILogger
from app.core.config import settings

logger = logging.getLogger(__name__)

def process_memory_embeddings(
    db: Optional[Session] = None,
    memory_id: Optional[uuid.UUID] = None,
    workspace_id: Optional[uuid.UUID] = None,
    text: str = "",
    chunk_size: Optional[int] = None,
    chunk_overlap: Optional[int] = None,
    strategy: str = "recursive"
):
    """
    Background task to process a memory:
    1. Chunk the text
    2. Generate embeddings
    3. Save chunks to DB
    4. Upsert to Qdrant
    5. Update memory status
    """
    if memory_id is None or workspace_id is None:
        logger.error("process_memory_embeddings called without memory_id or workspace_id")
        return

    start_time = time.perf_counter()
    close_db = False
    if db is None or not db.is_active:
        db = SessionLocal()
        close_db = True

    try:
        logger.info(f"Starting embedding process for memory {memory_id} (workspace {workspace_id})")
        
        memory = db.query(Memory).filter(Memory.id == memory_id).first()
        tags = memory.tags if memory and memory.tags else []
        title = memory.title if memory else ""
        source = memory.source if memory else "upload"

        # 1. Chunking
        chunking_engine = ChunkingEngine(
            chunk_size=chunk_size or settings.chunk_size, 
            chunk_overlap=chunk_overlap or settings.chunk_overlap
        )
        chunks = chunking_engine.chunk_text(text, strategy=strategy)
        
        if not chunks:
            logger.warning(f"No chunks generated for memory {memory_id}")
            _update_status(db, memory_id, "completed")
            return
            
        # 2. Embeddings
        embeddings = EmbeddingEngine.generate_embeddings_batch(chunks)
        
        # 3. Save to DB and 4. Qdrant
        qdrant = QdrantEngine()
        chunk_ids = []
        db_chunks = []
        payloads = []
        
        for i, (chunk_text, vector) in enumerate(zip(chunks, embeddings)):
            chunk_id = uuid.uuid4()
            chunk_ids.append(chunk_id)
            
            db_chunk = Chunk(
                id=chunk_id,
                memory_id=memory_id,
                workspace_id=workspace_id,
                chunk_index=i,
                content=chunk_text,
                vector_id=str(chunk_id),
                metadata_={"strategy": strategy, "char_count": len(chunk_text)}
            )
            db_chunks.append(db_chunk)
            
            payloads.append({
                "memory_id": str(memory_id),
                "workspace_id": str(workspace_id),
                "chunk_index": i,
                "content": chunk_text,
                "text": chunk_text,
                "tags": tags,
                "title": title,
                "source": source
            })
            
        # Bulk save to DB
        # Remove any existing chunks for this memory if rebuilding
        db.query(Chunk).filter(Chunk.memory_id == memory_id).delete()
        db.add_all(db_chunks)
        db.commit()
        
        # Upsert to Qdrant
        qdrant.upsert_chunks(
            workspace_id=workspace_id,
            memory_id=memory_id,
            chunk_ids=chunk_ids,
            embeddings=embeddings,
            payloads=payloads,
            chunks=chunks,
            vectors=embeddings
        )
        
        # 5. Update Status
        _update_status(db, memory_id, "completed")
        duration_ms = (time.perf_counter() - start_time) * 1000.0
        AILogger.log_embedding(str(memory_id), len(chunks), duration_ms)
        logger.info(f"Successfully processed {len(chunks)} chunks for memory {memory_id} in {duration_ms:.2f}ms")
        
    except Exception as e:
        AILogger.log_error(f"Error processing embeddings for memory {memory_id}", e)
        _update_status(db, memory_id, "failed", error_message=str(e))
    finally:
        if close_db:
            db.close()
        
def _update_status(db: Optional[Session], memory_id: uuid.UUID, status: str, error_message: Optional[str] = None):
    close_db = False
    if db is None or not db.is_active:
        db = SessionLocal()
        close_db = True
    try:
        memory = db.query(Memory).filter(Memory.id == memory_id).first()
        if memory:
            memory.embedding_status = status
            if error_message:
                meta = dict(memory.metadata_ or {})
                meta["error"] = error_message
                memory.metadata_ = meta
            db.commit()
    except Exception as e:
        logger.error(f"Failed to update status for {memory_id}: {str(e)}")
    finally:
        if close_db:
            db.close()
