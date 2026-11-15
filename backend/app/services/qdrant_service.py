from app.engine.qdrant import QdrantEngine


def test_qdrant_connection() -> bool:
    try:
        engine = QdrantEngine()
        engine.client.get_collections()
        return True

    except Exception as exc:
        print("QDRANT ERROR:", exc)
        return False
