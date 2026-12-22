"""Pruebas de integracion y seguridad: Identidad, CSRF (SEC-05), Aislamiento (SEC-01) y RBAC."""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.session import get_db_session
from app.main import create_app
from app.models import AuditLog


@pytest.fixture
async def test_app_and_session() -> AsyncIterator[
    tuple[AsyncClient, async_sessionmaker[AsyncSession]]
]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    app = create_app()

    async def _override_db() -> AsyncIterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = _override_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client, session_factory

    app.dependency_overrides.clear()
    await engine.dispose()


async def test_auth_lifecycle_and_refresh_rotation(
    test_app_and_session: tuple[AsyncClient, async_sessionmaker[AsyncSession]],
) -> None:
    client, _ = test_app_and_session

    # 1. Primer usuario registrado -> is_super_admin = True + espacio inicial "Personal"
    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "admin@example.com",
            "full_name": "Admin Aether",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["user"]["is_super_admin"] is True
    csrf = data["csrf_token"]

    # 2. /me funciona con cookie HttpOnly
    me = await client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "admin@example.com"

    # 3. Refresh token rotatorio
    old_refresh = client.cookies.get("aether_refresh")
    assert old_refresh is not None
    ref = await client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": csrf})
    assert ref.status_code == 200
    new_csrf = ref.json()["csrf_token"]
    new_refresh = client.cookies.get("aether_refresh")
    assert new_refresh is not None and new_refresh != old_refresh

    # 4. Reutilizar refresh token revocado -> 401 RFC 9457
    client.cookies.set("aether_refresh", old_refresh, path="/api/v1/auth")
    reuse = await client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": new_csrf})
    assert reuse.status_code == 401
    assert reuse.headers.get("content-type", "").startswith("application/problem+json")

    # 5. Login correcto e incorrecto
    bad = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "wrong"},
    )
    assert bad.status_code == 401
    ok = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "StrongPassword123!"},
    )
    assert ok.status_code == 200


async def test_csrf_protection_sec_05(
    test_app_and_session: tuple[AsyncClient, async_sessionmaker[AsyncSession]],
) -> None:
    client, _ = test_app_and_session
    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "csrf@example.com",
            "full_name": "CSRF User",
            "password": "StrongPassword123!",
        },
    )
    csrf = reg.json()["csrf_token"]

    # Sin X-CSRF-Token -> 403 RFC 9457
    denied = await client.post("/api/v1/workspaces", json={"name": "Sin CSRF"})
    assert denied.status_code == 403
    assert denied.headers.get("content-type", "").startswith("application/problem+json")

    # Con X-CSRF-Token valido -> 201
    allowed = await client.post(
        "/api/v1/workspaces",
        json={"name": "Con CSRF"},
        headers={"X-CSRF-Token": csrf},
    )
    assert allowed.status_code == 201


async def test_cross_workspace_isolation_and_rbac_sec_01(
    test_app_and_session: tuple[AsyncClient, async_sessionmaker[AsyncSession]],
) -> None:
    client, session_factory = test_app_and_session

    # Usuario 1 (super_admin) crea espacio y luego lo probamos desde usuarios no-admin
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "root@example.com",
            "full_name": "Root User",
            "password": "StrongPassword123!",
        },
    )

    # Usuario A (no super_admin)
    reg_a = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "alice@example.com",
            "full_name": "Alice",
            "password": "StrongPassword123!",
        },
    )
    assert reg_a.json()["user"]["is_super_admin"] is False
    csrf_a = reg_a.json()["csrf_token"]
    ws_a_id = (await client.get("/api/v1/workspaces")).json()[0]["id"]

    # Alice crea carpeta y coleccion en su espacio
    folder = await client.post(
        f"/api/v1/workspaces/{ws_a_id}/folders",
        json={"name": "Docs"},
        headers={"X-CSRF-Token": csrf_a},
    )
    assert folder.status_code == 201
    col = await client.post(
        f"/api/v1/workspaces/{ws_a_id}/collections",
        json={"name": "Base RAG", "folder_id": folder.json()["id"]},
        headers={"X-CSRF-Token": csrf_a},
    )
    assert col.status_code == 201

    # Usuario B (Bob, no miembro) intenta acceder al espacio de Alice -> 403 + audit_logs
    reg_b = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "bob@example.com",
            "full_name": "Bob",
            "password": "StrongPassword123!",
        },
    )
    csrf_b = reg_b.json()["csrf_token"]
    denied = await client.get(f"/api/v1/workspaces/{ws_a_id}/collections")
    assert denied.status_code == 403

    async with session_factory() as db:
        audits = (
            await db.execute(select(AuditLog).where(AuditLog.action == "security.denied"))
        ).scalars().all()
        assert len(audits) >= 1

    # Alice agrega a Bob como viewer
    login_a = await client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "StrongPassword123!"},
    )
    csrf_a = login_a.json()["csrf_token"]
    add_viewer = await client.post(
        f"/api/v1/workspaces/{ws_a_id}/members",
        json={"email": "bob@example.com", "role": "viewer"},
        headers={"X-CSRF-Token": csrf_a},
    )
    assert add_viewer.status_code == 201

    # Bob (viewer) puede leer (200) pero no crear carpetas (403)
    login_b = await client.post(
        "/api/v1/auth/login",
        json={"email": "bob@example.com", "password": "StrongPassword123!"},
    )
    csrf_b = login_b.json()["csrf_token"]
    assert (await client.get(f"/api/v1/workspaces/{ws_a_id}/folders")).status_code == 200
    assert (
        await client.post(
            f"/api/v1/workspaces/{ws_a_id}/folders",
            json={"name": "No permitido"},
            headers={"X-CSRF-Token": csrf_b},
        )
    ).status_code == 403

    # Alice asciende a Bob a member: puede crear carpeta (201) pero no gestionar miembros (403)
    login_a = await client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "StrongPassword123!"},
    )
    await client.post(
        f"/api/v1/workspaces/{ws_a_id}/members",
        json={"email": "bob@example.com", "role": "member"},
        headers={"X-CSRF-Token": login_a.json()["csrf_token"]},
    )
    login_b = await client.post(
        "/api/v1/auth/login",
        json={"email": "bob@example.com", "password": "StrongPassword123!"},
    )
    csrf_b = login_b.json()["csrf_token"]
    assert (
        await client.post(
            f"/api/v1/workspaces/{ws_a_id}/folders",
            json={"name": "Permitida"},
            headers={"X-CSRF-Token": csrf_b},
        )
    ).status_code == 201
    assert (
        await client.post(
            f"/api/v1/workspaces/{ws_a_id}/members",
            json={"email": "root@example.com", "role": "viewer"},
            headers={"X-CSRF-Token": csrf_b},
        )
    ).status_code == 403
