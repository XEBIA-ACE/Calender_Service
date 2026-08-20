"""Tests for the /health endpoint."""

from fastapi.testclient import TestClient

from app.adapters.http_api import app

client = TestClient(app)


def test_health_returns_200() -> None:
    response = client.get("/health")
    assert response.status_code == 200


def test_health_response_body() -> None:
    response = client.get("/health")
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "calendar-integration-service"


def test_health_content_type_is_json() -> None:
    response = client.get("/health")
    assert "application/json" in response.headers["content-type"]
