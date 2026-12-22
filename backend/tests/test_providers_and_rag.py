"""Pruebas de Fase 3: Proveedores (SEC-04, SEC-07), CircuitBreaker, Documentos (SEC-06) y RAG."""

from __future__ import annotations

import io
import zipfile
from collections.abc import AsyncIterator

import docx
import pytest
from httpx import ASGITransport, AsyncClient
from pypdf import PdfWriter
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.core.errors import AetherError
from app.db.base import Base
from app.db.session import get_db_session
from app.main import create_app
from app.modules.providers.adapters.anthropic import AnthropicAdapter
from app.modules.providers.adapters.base import CircuitBreaker


@pytest.fixture
async def phase3_client(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[AsyncClient]:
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


def _make_valid_pdf() -> bytes:
    buf = io.BytesIO()
    w = PdfWriter()
    w.add_blank_page(width=612, height=792)
    w.write(buf)
    return buf.getvalue()


def _make_valid_docx(text: str) -> bytes:
    buf = io.BytesIO()
    d = docx.Document()
    d.add_paragraph(text)
    d.save(buf)
    return buf.getvalue()


def _make_zip_bomb_docx() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for i in range(505):
            zf.writestr(f"word/e_{i}.xml", "<x/>")
    return buf.getvalue()


async def test_providers_ssrf_and_secret_masking(phase3_client: AsyncClient) -> None:
    client = phase3_client
    reg = await client.post(
        "/api/v1/auth/register",
        json={"email": "owner@example.com", "full_name": "Owner", "password": "Password123!"},
    )
    csrf = reg.json()["csrf_token"]
    ws_id = (await client.get("/api/v1/workspaces")).json()[0]["id"]

    # SEC-04: SSRF bloqueado
    ssrf = await client.post(
        f"/api/v1/workspaces/{ws_id}/providers",
        json={
            "name": "Bad Metadata",
            "kind": "openai_compatible",
            "base_url": "http://169.254.169.254/latest/meta-data",
        },
        headers={"X-CSRF-Token": csrf},
    )
    assert ssrf.status_code == 422

    # SEC-07: Ollama permitido y OpenAI-compatible cifra la clave y solo expone mascara
    ollama = await client.post(
        f"/api/v1/workspaces/{ws_id}/providers",
        json={"name": "Ollama Local", "kind": "ollama", "base_url": "http://ollama:11434"},
        headers={"X-CSRF-Token": csrf},
    )
    assert ollama.status_code == 201

    oai = await client.post(
        f"/api/v1/workspaces/{ws_id}/providers",
        json={
            "name": "OpenAI Cloud",
            "kind": "openai_compatible",
            "base_url": "https://api.openai.com",
            "api_key": "sk-secret-key-9999abcd",
        },
        headers={"X-CSRF-Token": csrf},
    )
    assert oai.status_code == 201
    body = oai.json()
    assert body["api_key_masked"] == "sk-...abcd"
    assert "sk-secret-key" not in str(body)

    # Registrar modelo en el proveedor
    model_resp = await client.post(
        f"/api/v1/workspaces/{ws_id}/providers/{ollama.json()['id']}/models",
        json={"model_name": "qwen2.5:3b", "display_name": "Qwen 2.5 3B"},
        headers={"X-CSRF-Token": csrf},
    )
    assert model_resp.status_code == 201


async def test_anthropic_embed_unsupported_and_circuit_breaker() -> None:
    adapter = AnthropicAdapter(base_url="https://api.anthropic.com", api_key="sk-ant-test")
    with pytest.raises(AetherError) as exc_info:
        await adapter.embed(model="none", texts=["hola"])
    assert exc_info.value.status == 400

    cb = CircuitBreaker(failure_threshold=5, recovery_seconds=30.0)
    for _ in range(5):
        cb.record_failure()
    assert cb.state == "open"
    assert cb.allow_request() is False


async def test_documents_security_and_rag_isolation(phase3_client: AsyncClient) -> None:
    client = phase3_client
    reg_a = await client.post(
        "/api/v1/auth/register",
        json={"email": "alice@example.com", "full_name": "Alice", "password": "Password123!"},
    )
    csrf_a = reg_a.json()["csrf_token"]
    ws_a = (await client.get("/api/v1/workspaces")).json()[0]["id"]
    col_a = (
        await client.post(
            f"/api/v1/workspaces/{ws_a}/collections",
            json={"name": "Manuales"},
            headers={"X-CSRF-Token": csrf_a},
        )
    ).json()["id"]

    # PDF valido
    r_pdf = await client.post(
        f"/api/v1/workspaces/{ws_a}/documents",
        data={"collection_id": col_a},
        files={"file": ("guia.pdf", _make_valid_pdf(), "application/pdf")},
        headers={"X-CSRF-Token": csrf_a},
    )
    assert r_pdf.status_code == 201

    # PDF corrupto -> 422
    r_bad_pdf = await client.post(
        f"/api/v1/workspaces/{ws_a}/documents",
        data={"collection_id": col_a},
        files={"file": ("corrupto.pdf", b"%PDF-1.4\n<<truncated", "application/pdf")},
        headers={"X-CSRF-Token": csrf_a},
    )
    assert r_bad_pdf.status_code == 422

    # DOCX zip-bomb -> 422
    r_bomb = await client.post(
        f"/api/v1/workspaces/{ws_a}/documents",
        data={"collection_id": col_a},
        files={
            "file": (
                "bomb.docx",
                _make_zip_bomb_docx(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        headers={"X-CSRF-Token": csrf_a},
    )
    assert r_bomb.status_code == 422

    # DOCX valido -> RAG hibrido devuelve cita verificable envuelta en untrusted="true"
    r_docx = await client.post(
        f"/api/v1/workspaces/{ws_a}/documents",
        data={"collection_id": col_a},
        files={
            "file": (
                "arquitectura.docx",
                _make_valid_docx("Aether utiliza Valkey 8 y pgvector con busqueda hibrida RRF."),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        headers={"X-CSRF-Token": csrf_a},
    )
    assert r_docx.status_code == 201

    rag = await client.post(
        f"/api/v1/workspaces/{ws_a}/rag/query",
        json={"query": "Valkey pgvector RRF", "top_k": 3},
        headers={"X-CSRF-Token": csrf_a},
    )
    assert rag.status_code == 200
    data = rag.json()
    assert len(data["citations"]) >= 1
    assert data["citations"][0]["filename"] == "arquitectura.docx"
    assert 'untrusted="true"' in data["untrusted_context"]
