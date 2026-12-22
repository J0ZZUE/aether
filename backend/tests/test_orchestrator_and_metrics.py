"""Pruebas de Bloque A: Prometheus /metrics, Run Traces, CRUD de chats y degradacion controlada."""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.db.base import Base
from app.db.session import get_db_session
from app.main import create_app


@pytest.fixture
async def block_a_client(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[AsyncClient]:
    monkeypatch.setenv("AETHER_ENV", "test")
    get_settings.cache_clear()

    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    app = create_app()

    async def _override_db() -> AsyncIterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = _override_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as client:
        yield client

    app.dependency_overrides.clear()
    await engine.dispose()
    get_settings.cache_clear()


async def test_metrics_traces_and_conversation_crud(block_a_client: AsyncClient) -> None:
    client = block_a_client
    reg = await client.post(
        "/api/v1/auth/register",
        json={"email": "ops@example.com", "full_name": "Ops", "password": "Password123!"},
    )
    csrf = reg.json()["csrf_token"]
    ws_id = (await client.get("/api/v1/workspaces")).json()[0]["id"]

    # Coleccion + doc + conversacion
    col = (
        await client.post(
            f"/api/v1/workspaces/{ws_id}/collections",
            json={"name": "Docs"},
            headers={"X-CSRF-Token": csrf},
        )
    ).json()["id"]
    await client.post(
        f"/api/v1/workspaces/{ws_id}/documents",
        data={"collection_id": col},
        files={"file": ("guia.txt", b"Aether usa Prometheus y Run Trace Inspector.", "text/plain")},
        headers={"X-CSRF-Token": csrf},
    )
    conv = await client.post(
        f"/api/v1/workspaces/{ws_id}/conversations",
        json={"title": "Inicial"},
        headers={"X-CSRF-Token": csrf},
    )
    conv_id = conv.json()["id"]

    # Renombrar conversacion
    renamed = await client.patch(
        f"/api/v1/workspaces/{ws_id}/conversations/{conv_id}",
        json={"title": "Observabilidad v0.2"},
        headers={"X-CSRF-Token": csrf},
    )
    assert renamed.status_code == 200
    assert renamed.json()["title"] == "Observabilidad v0.2"

    # Ejecutar run con RAG -> devuelve event: trace, citation, markdown inline [1]
    sse = await client.post(
        f"/api/v1/workspaces/{ws_id}/runs/stream",
        json={"conversation_id": conv_id, "prompt": "Prometheus trace", "use_rag": True},
        headers={"X-CSRF-Token": csrf},
    )
    assert sse.status_code == 200
    assert "event: trace" in sse.text
    assert "event: citation" in sse.text
    assert "[1]" in sse.text

    # Consultar Run Traces
    runs = (
        await client.get(f"/api/v1/workspaces/{ws_id}/conversations/{conv_id}/runs")
    ).json()
    assert len(runs) == 1
    assert len(runs[0]["citations"]) >= 1
    assert runs[0]["latency_ms"] >= 0

    # /metrics Prometheus real
    metrics = await client.get("/metrics")
    assert metrics.status_code == 200
    assert "aether_http_requests_total" in metrics.text
    assert "aether_runs_total" in metrics.text

    # Eliminar conversacion
    deleted = await client.delete(
        f"/api/v1/workspaces/{ws_id}/conversations/{conv_id}",
        headers={"X-CSRF-Token": csrf},
    )
    assert deleted.status_code == 204
