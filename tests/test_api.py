import pytest
from fastapi.testclient import TestClient
from server import app
import os

client = TestClient(app)

def test_read_root():
    # root is not defined but it should return 404
    response = client.get("/")
    assert response.status_code == 404

def test_research_start_validation():
    # Test validation error (missing topic)
    response = client.post("/research/start", json={})
    assert response.status_code == 422

def test_get_status_not_found():
    response = client.get("/research/status/non-existent-id")
    assert response.status_code == 404

def test_get_result_not_found():
    response = client.get("/research/result/non-existent-id")
    assert response.status_code == 404
