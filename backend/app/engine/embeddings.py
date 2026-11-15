import os
import time
import threading
import logging
from typing import Dict, List, Optional
from app.core.config import settings
from app.core.logging import AILogger

logger = logging.getLogger(__name__)

# Placeholder for lazy loading and unittest.mock patching compatibility
SentenceTransformer = None

class EmbeddingEngine:
    _model = None
    _lock = threading.Lock()
    _cache: Dict[str, List[float]] = {}
    _max_cache_size = 5000
    
    # Store initial configuration for health checks
    _device = settings.embedding_device
    _dimension = None

    @classmethod
    def _get_model(cls):
        global SentenceTransformer
        
        if cls._model is None:
            with cls._lock:
                if cls._model is None:
                    # Configure HuggingFace cache to persist
                    if settings.embedding_cache_dir:
                        os.environ["HF_HOME"] = settings.embedding_cache_dir
                        os.environ["TRANSFORMERS_CACHE"] = settings.embedding_cache_dir

                    if settings.embedding_thread_limit:
                        import torch
                        torch.set_num_threads(settings.embedding_thread_limit)
                        torch.set_num_interop_threads(settings.embedding_thread_limit)

                    if SentenceTransformer is None:
                        try:
                            import sentence_transformers
                            SentenceTransformer = sentence_transformers.SentenceTransformer
                        except ImportError:
                            raise RuntimeError("sentence-transformers is not installed. Run: pip install sentence-transformers")
                    
                    start_time = time.perf_counter()
                    logger.info(f"[EMBEDDING_MODEL_LOAD] Starting load for {settings.embedding_model} on {cls._device}")
                    print(f"[EMBEDDING] Loading model {settings.embedding_model} on {cls._device}")
                    
                    model = SentenceTransformer(
                        settings.embedding_model, 
                        device=cls._device
                    )
                    
                    cls._dimension = model.get_embedding_dimension() if hasattr(model, "get_embedding_dimension") else model.get_sentence_embedding_dimension()
                    cls._model = model
                    
                    duration_ms = (time.perf_counter() - start_time) * 1000.0
                    logger.info(f"[EMBEDDING] Model loaded in {duration_ms/1000.0:.2f}s")
                    logger.info(f"[EMBEDDING_MODEL_LOAD] model={settings.embedding_model} device={cls._device} duration_ms={duration_ms:.2f}")

        return cls._model

    @classmethod
    def warm_up(cls):
        """
        Loads the model and executes a tiny warm-up embedding to fully initialize PyTorch/ONNX internals.
        Validates the output dimension against settings.
        """
        start_time = time.perf_counter()
        model = cls._get_model()
        
        # Tiny warm-up embedding
        vector = model.encode("embedding warmup", normalize_embeddings=settings.embedding_normalize)
        dimension = len(vector.tolist()) if hasattr(vector, "tolist") else len(vector)
        
        if dimension != settings.qdrant_vector_size:
            raise ValueError(
                f"Embedding dimension mismatch: Model outputs {dimension} but Qdrant expects {settings.qdrant_vector_size}. "
                "Update settings.qdrant_vector_size or use a compatible model."
            )
            
        duration_ms = (time.perf_counter() - start_time) * 1000.0
        print(f"[EMBEDDING] Warm-up completed in {duration_ms/1000.0:.2f}s")
        print(f"[EMBEDDING] Vector dimension verified: {dimension}")

    @classmethod
    def get_health(cls) -> dict:
        """
        Returns health status of the embedding engine.
        """
        loaded = cls._model is not None
        return {
            "status": "available" if loaded else "unloaded",
            "model": settings.embedding_model,
            "device": cls._device,
            "dimension": cls._dimension or (settings.qdrant_vector_size if not loaded else None),
            "loaded": loaded,
            "warm": loaded
        }

    @classmethod
    def embed_query(cls, text: str) -> List[float]:
        """
        Generate embedding for a single query string.
        """
        if not text or not text.strip():
            return []
            
        if text in cls._cache:
            return cls._cache[text]

        start_time = time.perf_counter()
        model = cls._get_model()
        
        # Encode
        vector = model.encode(text, normalize_embeddings=settings.embedding_normalize)
        vec_list = vector.tolist() if hasattr(vector, "tolist") else list(vector)
        
        # Cache management
        if len(cls._cache) >= cls._max_cache_size:
            keys_to_remove = list(cls._cache.keys())[:cls._max_cache_size // 5]
            for k in keys_to_remove:
                cls._cache.pop(k, None)
        cls._cache[text] = vec_list

        duration_ms = (time.perf_counter() - start_time) * 1000.0
        # Reduced logging: we no longer use single_text memory ID to avoid confusion
        logger.info(f"[EMBEDDING_QUERY] chars={len(text)} dimension={len(vec_list)} duration_ms={duration_ms:.2f}")
        return vec_list

    @classmethod
    def embed_documents(cls, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a batch of strings efficiently.
        """
        if not texts:
            return []

        start_time = time.perf_counter()
        results: List[Optional[List[float]]] = [None] * len(texts)
        uncached_indices = []
        uncached_texts = []

        for idx, t in enumerate(texts):
            if t in cls._cache:
                results[idx] = cls._cache[t]
            else:
                uncached_indices.append(idx)
                uncached_texts.append(t)

        if uncached_texts:
            model = cls._get_model()
            vectors = model.encode(
                uncached_texts,
                batch_size=settings.embedding_batch_size,
                show_progress_bar=False,
                normalize_embeddings=settings.embedding_normalize,
                convert_to_numpy=True
            )
            
            for idx, vec in zip(uncached_indices, vectors):
                vec_list = vec.tolist() if hasattr(vec, "tolist") else list(vec)
                results[idx] = vec_list
                
                if len(cls._cache) >= cls._max_cache_size:
                    keys_to_remove = list(cls._cache.keys())[:cls._max_cache_size // 5]
                    for k in keys_to_remove:
                        cls._cache.pop(k, None)
                cls._cache[texts[idx]] = vec_list

        duration_ms = (time.perf_counter() - start_time) * 1000.0
        avg_ms = duration_ms / len(texts) if texts else 0.0
        dimension = len(results[0]) if results and results[0] else 0
        logger.info(f"[EMBEDDING_BATCH] chunks={len(texts)} batch_size={settings.embedding_batch_size} dimension={dimension} duration_ms={duration_ms:.2f} average_ms={avg_ms:.2f}")
        return [r for r in results if r is not None]  # type: ignore

    @classmethod
    def generate_embedding(cls, text: str) -> List[float]:
        """
        Alias for embed_query for backward compatibility.
        """
        return cls.embed_query(text)

    @classmethod
    def generate_embeddings_batch(cls, texts: List[str]) -> List[List[float]]:
        """
        Alias for embed_documents for backward compatibility.
        """
        return cls.embed_documents(texts)

    @classmethod
    def generate_embeddings(cls, texts: List[str]) -> List[List[float]]:
        """
        Alias for embed_documents for compatibility with Embedder class.
        """
        return cls.embed_documents(texts)

    @classmethod
    def clear_cache(cls):
        cls._cache.clear()
