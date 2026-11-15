from fastapi.testclient import TestClient

def test_root_endpoint(client: TestClient):
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "version" in data
    assert "backend is running" in data.get("message", "")

def test_health_endpoint(client: TestClient):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "database" in data
    assert "qdrant" in data
    assert "embeddings" in data

def test_ai_health_endpoint(client: TestClient):
    response = client.get("/api/v1/health/ai")
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") in ("healthy", "unavailable", "available")
