from fastapi.testclient import TestClient
from unittest.mock import patch

# Note: Normally we'd import the initialized test app here
# from tests.conftest import client

def test_semantic_search_requires_auth(client: TestClient):
    # Dummy UUID for workspace
    workspace_id = "123e4567-e89b-12d3-a456-426614174000"
    
    response = client.post(
        f"/api/v1/workspaces/{workspace_id}/context/semantic-search",
        json={"query": "test"}
    )
    
    # Expect 401 because we didn't provide a token
    assert response.status_code == 401

def test_upload_requires_auth(client: TestClient):
    workspace_id = "123e4567-e89b-12d3-a456-426614174000"
    
    response = client.post(
        f"/api/v1/workspaces/{workspace_id}/context/upload/text",
        json={"title": "test", "text": "test content"}
    )
    
    assert response.status_code == 401
