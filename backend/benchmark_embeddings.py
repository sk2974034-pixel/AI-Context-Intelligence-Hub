import time
import statistics
import sys
from app.core.config import settings
from app.engine.embeddings import EmbeddingEngine

def run_benchmark():
    print("="*50)
    print("EMBEDDING SUBSYSTEM BENCHMARK")
    print("="*50)
    
    # 1. Measure Cold Load
    print("\n--- Cold Load ---")
    start_time = time.perf_counter()
    model = EmbeddingEngine._get_model()
    cold_load_time = (time.perf_counter() - start_time) * 1000.0
    
    print(f"Model: {settings.embedding_model}")
    print(f"Device: {settings.embedding_device}")
    
    dimension = len(EmbeddingEngine.embed_query("warmup"))
    print(f"Dimension: {dimension}")
    print(f"Cold load: {cold_load_time:.2f} ms")
    
    # 2. Measure Warm Query Embeddings
    print("\n--- Warm query runs ---")
    query_text = "What is the meaning of life, the universe, and everything?"
    iterations = 10
    query_times = []
    
    for i in range(iterations):
        t0 = time.perf_counter()
        _ = EmbeddingEngine.embed_query(f"{query_text} {i}")
        t1 = time.perf_counter()
        query_times.append((t1 - t0) * 1000.0)
        
    print(f"  min: {min(query_times):.2f} ms")
    print(f"  mean: {statistics.mean(query_times):.2f} ms")
    print(f"  median: {statistics.median(query_times):.2f} ms")
    print(f"  max: {max(query_times):.2f} ms")
    
    # 3. Measure Batch Embedding
    print("\n--- Batch ---")
    chunks = [
        "This is a representative document chunk describing some AI features.",
        "Another chunk that contains some text about how neural networks work.",
        "Semantic search uses embeddings to find similar text in a vector database.",
        "RAG (Retrieval-Augmented Generation) combines search with LLMs."
    ] * (settings.embedding_batch_size // 4 + 1)
    
    # Slice exactly to batch size
    batch_chunks = chunks[:settings.embedding_batch_size]
    
    t0 = time.perf_counter()
    batch_vectors = EmbeddingEngine.embed_documents(batch_chunks)
    t1 = time.perf_counter()
    
    batch_total = (t1 - t0) * 1000.0
    batch_avg = batch_total / len(batch_chunks)
    
    print(f"  chunks: {len(batch_chunks)}")
    print(f"  total: {batch_total:.2f} ms")
    print(f"  average: {batch_avg:.2f} ms per chunk")
    
    print("\nBenchmark completed.")

if __name__ == "__main__":
    run_benchmark()
