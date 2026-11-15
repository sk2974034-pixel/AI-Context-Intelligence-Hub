import pytest
from app.engine.chunking import ChunkingEngine

def test_fixed_size_chunking():
    engine = ChunkingEngine(chunk_size=10, chunk_overlap=2)
    text = "1234567890abcdefghij"
    chunks = engine.chunk_text(text, strategy="fixed")
    
    assert len(chunks) == 3
    assert chunks[0] == "1234567890"
    assert chunks[1] == "90abcdefgh"
    assert chunks[2] == "ghij"

def test_paragraph_chunking():
    engine = ChunkingEngine(chunk_size=50, chunk_overlap=0)
    text = "Para 1\n\nPara 2\n\nPara 3"
    chunks = engine.chunk_text(text, strategy="paragraph")
    
    assert len(chunks) == 3
    assert chunks[0] == "Para 1"
    assert chunks[1] == "Para 2"
    assert chunks[2] == "Para 3"

def test_recursive_chunking():
    engine = ChunkingEngine(chunk_size=50, chunk_overlap=10)
    text = "This is a sentence. This is another sentence. A very long paragraph might be split if it exceeds the chunk size limit."
    chunks = engine.chunk_text(text, strategy="recursive")
    
    # Just checking it chunks properly without crashing and respects bounds loosely
    for chunk in chunks:
        assert len(chunk) <= 50
