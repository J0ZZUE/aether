"""Pruebas de health check, X-Request-ID y errores RFC 9457."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_and_request_id() -> None:
    client = TestClient(app)
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["service"] == "aether-api"
    assert resp.headers.get("X-Request-ID")


def test_rfc9457_on_not_found() -> None:
    client = TestClient(app)
    resp = client.get("/api/v1/does-not-exist")
    assert resp.status_code == 404
    assert resp.headers.get("content-type", "").startswith("application/problem+json")
    body = resp.json()
    assert body["status"] == 404
    assert body["request_id"]
