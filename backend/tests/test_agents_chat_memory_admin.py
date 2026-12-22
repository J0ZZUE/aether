"""Pruebas de Fase 4: Agentes (SEC-03), Memoria, Conversaciones/SSE, Cuotas y Auditoria."""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.db.base import Base
from app.db.session import get_db_session
from app.main import create_app
from app.models import AuditLog


@pytest.fixture
async def phase4_client(
    monkeypatch: pytest.MonkeyPatch,
) -> AsyncIterator[tuple[AsyncClient, async_sessionmaker[AsyncSession]]]:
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
        yield client, session_factory

    app.dependency_overrides.clear()
    await engine.dispose()
    get_settings.cache_clear()


async def test_agents_default_deny_and_prompt_versioning(
    phase4_client: tuple[AsyncClient, async_sessionmaker[AsyncSession]],
) -> None:
    client, session_factory = phase4_client

    reg = await client.post(
        "/api/v1/auth/register",
        json={"email": "admin@example.com", "full_name": "Admin", "password": "Password123!"},
    )
    csrf = reg.json()["csrf_token"]
    ws_id = (await client.get("/api/v1/workspaces")).json()[0]["id"]

    # Crear agente con calculator y memory_write
    agent_resp = await client.post(
        f"/api/v1/workspaces/{ws_id}/agents",
        json={
            "name": "Asistente Tecnico",
            "system_prompt": "Responde con rigor.",
            "allowed_tools": ["calculator", "memory_write"],
        },
        headers={"X-CSRF-Token": csrf},
    )
    assert agent_resp.status_code == 201
    agent_id = agent_resp.json()["id"]
    assert agent_resp.json()["prompt_version"] == 1

    # Editar system_prompt incrementa prompt_version a 2
    patched = await client.patch(
        f"/api/v1/workspaces/{ws_id}/agents/{agent_id}",
        json={"system_prompt": "Responde siempre con citas verificables."},
        headers={"X-CSRF-Token": csrf},
    )
    assert patched.status_code == 200
    assert patched.json()["prompt_version"] == 2

    # Ejecutar calculator (permitida)
    calc = await client.post(
        f"/api/v1/workspaces/{ws_id}/agents/{agent_id}/tools/execute",
        json={"tool_name": "calculator", "args": {"expression": "(10 + 5) * 2"}},
        headers={"X-CSRF-Token": csrf},
    )
    assert calc.status_code == 200
    assert calc.json()["result"]["result"] == 30.0

    # Herramienta no habilitada en el agente -> 403 + audit_logs
    denied = await client.post(
        f"/api/v1/workspaces/{ws_id}/agents/{agent_id}/tools/execute",
        json={"tool_name": "datetime_utc", "args": {}},
        headers={"X-CSRF-Token": csrf},
    )
    assert denied.status_code == 403

    # SEC-03: viewer bloqueado en memory_write
    await client.post(
        "/api/v1/auth/register",
        json={"email": "viewer@example.com", "full_name": "Viewer", "password": "Password123!"},
    )
    login_admin = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "Password123!"},
    )
    await client.post(
        f"/api/v1/workspaces/{ws_id}/members",
        json={"email": "viewer@example.com", "role": "viewer"},
        headers={"X-CSRF-Token": login_admin.json()["csrf_token"]},
    )
    login_viewer = await client.post(
        "/api/v1/auth/login",
        json={"email": "viewer@example.com", "password": "Password123!"},
    )
    viewer_denied = await client.post(
        f"/api/v1/workspaces/{ws_id}/agents/{agent_id}/tools/execute",
        json={"tool_name": "memory_write", "args": {"key": "k", "content": "v"}},
        headers={"X-CSRF-Token": login_viewer.json()["csrf_token"]},
    )
    assert viewer_denied.status_code == 403

    async with session_factory() as db:
        events = (
            await db.execute(select(AuditLog).where(AuditLog.action == "agent.tool_denied"))
        ).scalars().all()
        assert len(events) == 2


async def test_memory_conversations_sse_quotas_and_audit(
    phase4_client: tuple[AsyncClient, async_sessionmaker[AsyncSession]],
) -> None:
    client, _ = phase4_client
    reg = await client.post(
        "/api/v1/auth/register",
        json={"email": "user@example.com", "full_name": "User", "password": "Password123!"},
    )
    csrf = reg.json()["csrf_token"]
    ws_id = (await client.get("/api/v1/workspaces")).json()[0]["id"]

    # Memoria persistente: crear, listar y borrar
    mem = await client.post(
        f"/api/v1/workspaces/{ws_id}/memories",
        json={"key": "idioma", "content": "Responder en espanol"},
        headers={"X-CSRF-Token": csrf},
    )
    assert mem.status_code == 201
    mem_id = mem.json()["id"]
    assert len((await client.get(f"/api/v1/workspaces/{ws_id}/memories")).json()) == 1
    assert (
        await client.delete(
            f"/api/v1/workspaces/{ws_id}/memories/{mem_id}",
            headers={"X-CSRF-Token": csrf},
        )
    ).status_code == 204

    # Crear coleccion + subir TXT + conversacion + streaming SSE con citas
    col = (
        await client.post(
            f"/api/v1/workspaces/{ws_id}/collections",
            json={"name": "Notas"},
            headers={"X-CSRF-Token": csrf},
        )
    ).json()["id"]
    await client.post(
        f"/api/v1/workspaces/{ws_id}/documents",
        data={"collection_id": col},
        files={"file": ("notas.txt", b"Aether soporta streaming SSE y Valkey 8.", "text/plain")},
        headers={"X-CSRF-Token": csrf},
    )
    conv = await client.post(
        f"/api/v1/workspaces/{ws_id}/conversations",
        json={"title": "Prueba SSE"},
        headers={"X-CSRF-Token": csrf},
    )
    assert conv.status_code == 201
    conv_id = conv.json()["id"]

    sse = await client.post(
        f"/api/v1/workspaces/{ws_id}/runs/stream",
        json={"conversation_id": conv_id, "prompt": "Valkey SSE", "use_rag": True},
        headers={"X-CSRF-Token": csrf},
    )
    assert sse.status_code == 200
    body = sse.text
    assert "event: citation" in body
    assert "event: token" in body
    assert "event: usage" in body
    assert "event: done" in body

    # Mensajes persistidos (user + assistant)
    msgs = (await client.get(f"/api/v1/workspaces/{ws_id}/conversations/{conv_id}/messages")).json()
    assert len(msgs) == 2

    # Cuota FinOps excedida -> 429 RFC 9457
    q = await client.put(
        f"/api/v1/workspaces/{ws_id}/admin/quota",
        json={
            "max_tokens_daily": 1,
            "max_tokens_monthly": 100,
            "max_cost_usd_monthly": 1.0,
            "fallback_to_local": True,
        },
        headers={"X-CSRF-Token": csrf},
    )
    assert q.status_code == 200

    blocked = await client.post(
        f"/api/v1/workspaces/{ws_id}/runs/stream",
        json={"conversation_id": conv_id, "prompt": "Otra consulta"},
        headers={"X-CSRF-Token": csrf},
    )
    assert blocked.status_code == 429

    # Uso y auditoria
    usage = (await client.get(f"/api/v1/workspaces/{ws_id}/admin/usage")).json()
    assert usage["total_runs"] == 1
    assert usage["tokens_in"] >= 1
    audits = (await client.get(f"/api/v1/workspaces/{ws_id}/admin/audit-logs")).json()
    assert len(audits) >= 1
