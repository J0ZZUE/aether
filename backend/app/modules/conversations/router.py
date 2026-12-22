"""Endpoints de Conversaciones, streaming SSE, Run Traces y cancelacion cooperativa."""

from __future__ import annotations

import json
import time
import uuid
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.errors import AetherError
from app.core.metrics import RUN_TOKENS, RUNS_TOTAL
from app.core.security import KeyVault
from app.db.session import get_db_session
from app.models.admin import WorkspaceQuota
from app.models.agent import Agent
from app.models.conversation import Conversation, Message, Run, RunCitation
from app.models.identity import User
from app.models.provider import ModelProvider, ProviderKind
from app.models.workspace import Workspace, WorkspaceRole
from app.modules.conversations.cancel import cancel_registry
from app.modules.conversations.orchestrator import (
    build_rag_system_prompt,
    execute_provider_stream,
)
from app.modules.conversations.schemas import (
    ConversationCreate,
    ConversationPublic,
    ConversationUpdate,
    MessagePublic,
    RunStreamRequest,
    RunTraceCitation,
    RunTracePublic,
)
from app.modules.documents.pipeline import wrap_untrusted_chunks
from app.modules.documents.rag import hybrid_search
from app.modules.identity.deps import get_current_user, require_csrf
from app.modules.workspaces.deps import require_workspace_access

router = APIRouter(prefix="/workspaces/{workspace_id}", tags=["conversations"])
WRITE_ROLES = {WorkspaceRole.WORKSPACE_ADMIN, WorkspaceRole.MEMBER}


def _sse(event: str, payload: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


@router.get("/conversations", response_model=list[ConversationPublic])
async def list_conversations(
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[ConversationPublic]:
    rows = (
        await db.execute(
            select(Conversation)
            .where(Conversation.workspace_id == workspace.id)
            .order_by(Conversation.created_at.desc())
        )
    ).scalars().all()
    return [ConversationPublic.model_validate(c) for c in rows]


@router.post(
    "/conversations",
    response_model=ConversationPublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def create_conversation(
    payload: ConversationCreate,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> ConversationPublic:
    conv = Conversation(
        workspace_id=workspace.id,
        user_id=current_user.id,
        agent_id=payload.agent_id,
        model_config_id=payload.model_config_id,
        title=payload.title.strip(),
    )
    db.add(conv)
    await db.commit()
    await db.refresh(conv)
    return ConversationPublic.model_validate(conv)


@router.patch(
    "/conversations/{conversation_id}",
    response_model=ConversationPublic,
    dependencies=[Depends(require_csrf)],
)
async def rename_conversation(
    conversation_id: uuid.UUID,
    payload: ConversationUpdate,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    db: AsyncSession = Depends(get_db_session),
) -> ConversationPublic:
    conv = (
        await db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.workspace_id == workspace.id,
            )
        )
    ).scalar_one_or_none()
    if conv is None:
        raise AetherError(
            status=404,
            title="Conversacion no encontrada",
            detail="La conversacion no existe en este espacio.",
            error_type="https://aether.local/errors/not-found",
        )
    conv.title = payload.title.strip()
    await db.commit()
    await db.refresh(conv)
    return ConversationPublic.model_validate(conv)


@router.delete(
    "/conversations/{conversation_id}",
    status_code=204,
    dependencies=[Depends(require_csrf)],
)
async def delete_conversation(
    conversation_id: uuid.UUID,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    db: AsyncSession = Depends(get_db_session),
) -> None:
    conv = (
        await db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.workspace_id == workspace.id,
            )
        )
    ).scalar_one_or_none()
    if conv is None:
        raise AetherError(
            status=404,
            title="Conversacion no encontrada",
            detail="La conversacion no existe en este espacio.",
            error_type="https://aether.local/errors/not-found",
        )
    await db.delete(conv)
    await db.commit()


@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=list[MessagePublic],
)
async def list_messages(
    conversation_id: uuid.UUID,
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[MessagePublic]:
    conv = (
        await db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.workspace_id == workspace.id,
            )
        )
    ).scalar_one_or_none()
    if conv is None:
        raise AetherError(
            status=404,
            title="Conversacion no encontrada",
            detail="La conversacion no existe en este espacio.",
            error_type="https://aether.local/errors/not-found",
        )
    rows = (
        await db.execute(
            select(Message)
            .where(
                Message.conversation_id == conv.id,
                Message.workspace_id == workspace.id,
            )
            .order_by(Message.created_at.asc())
        )
    ).scalars().all()
    return [MessagePublic.model_validate(m) for m in rows]


@router.get(
    "/conversations/{conversation_id}/runs",
    response_model=list[RunTracePublic],
)
async def list_conversation_runs(
    conversation_id: uuid.UUID,
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[RunTracePublic]:
    runs = (
        await db.execute(
            select(Run)
            .where(Run.conversation_id == conversation_id, Run.workspace_id == workspace.id)
            .order_by(Run.created_at.desc())
            .limit(25)
        )
    ).scalars().all()
    traces: list[RunTracePublic] = []
    for r in runs:
        cits = (
            await db.execute(select(RunCitation).where(RunCitation.run_id == r.id))
        ).scalars().all()
        traces.append(
            RunTracePublic(
                id=r.id,
                model_name=r.model_name,
                provider_kind=r.provider_kind,
                status=r.status,
                tokens_in=r.tokens_in,
                tokens_out=r.tokens_out,
                cost_usd=r.cost_usd,
                latency_ms=r.latency_ms,
                created_at=r.created_at,
                citations=[
                    RunTraceCitation(
                        chunk_id=c.chunk_id,
                        document_id=c.document_id,
                        page_number=c.page_number,
                        excerpt=c.excerpt,
                        score=c.score,
                    )
                    for c in cits
                ],
            )
        )
    return traces


@router.post(
    "/runs/stream",
    dependencies=[Depends(require_csrf)],
)
async def stream_run(
    payload: RunStreamRequest,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> StreamingResponse:
    conv = (
        await db.execute(
            select(Conversation).where(
                Conversation.id == payload.conversation_id,
                Conversation.workspace_id == workspace.id,
            )
        )
    ).scalar_one_or_none()
    if conv is None:
        raise AetherError(
            status=404,
            title="Conversacion no encontrada",
            detail="La conversacion no existe en este espacio.",
            error_type="https://aether.local/errors/not-found",
        )

    quota = (
        await db.execute(
            select(WorkspaceQuota).where(WorkspaceQuota.workspace_id == workspace.id)
        )
    ).scalar_one_or_none()
    if quota is not None:
        since = datetime.now(UTC) - timedelta(days=1)
        used_stmt = select(
            func.coalesce(func.sum(Run.tokens_in + Run.tokens_out), 0)
        ).where(Run.workspace_id == workspace.id, Run.created_at >= since)
        used_today = int((await db.execute(used_stmt)).scalar_one())
        if used_today >= quota.max_tokens_daily:
            raise AetherError(
                status=429,
                title="Limite de tokens alcanzado",
                detail="El espacio alcanzo su cuota diaria configurada.",
                error_type="https://aether.local/errors/quota-exceeded",
            )

    agent: Agent | None = None
    if payload.agent_id is not None:
        agent = (
            await db.execute(
                select(Agent).where(
                    Agent.id == payload.agent_id,
                    Agent.workspace_id == workspace.id,
                )
            )
        ).scalar_one_or_none()

    provider: ModelProvider | None = None
    if payload.provider_id is not None:
        provider = (
            await db.execute(
                select(ModelProvider).where(
                    ModelProvider.id == payload.provider_id,
                    ModelProvider.workspace_id == workspace.id,
                    ModelProvider.is_enabled.is_(True),
                )
            )
        ).scalar_one_or_none()

    fallback_provider: ModelProvider | None = None
    if quota is None or quota.fallback_to_local:
        fallback_provider = (
            await db.execute(
                select(ModelProvider).where(
                    ModelProvider.workspace_id == workspace.id,
                    ModelProvider.kind == ProviderKind.OLLAMA.value,
                    ModelProvider.is_enabled.is_(True),
                )
            )
        ).scalars().first()

    t0 = time.perf_counter()
    db.add(
        Message(
            conversation_id=conv.id,
            workspace_id=workspace.id,
            role="user",
            content=payload.prompt,
        )
    )
    run = Run(
        workspace_id=workspace.id,
        conversation_id=conv.id,
        user_id=current_user.id,
        model_name=payload.model_name,
        provider_kind=payload.provider_kind,
        status="running",
    )
    db.add(run)
    await db.flush()

    citations = []
    if payload.use_rag:
        citations = await hybrid_search(
            db,
            workspace_id=workspace.id,
            query=payload.prompt,
            collection_ids=payload.collection_ids,
            top_k=payload.top_k,
        )
        for c in citations:
            db.add(
                RunCitation(
                    run_id=run.id,
                    chunk_id=c.chunk_id,
                    document_id=c.document_id,
                    page_number=c.page_number,
                    excerpt=c.excerpt,
                    score=c.score,
                )
            )

    untrusted = wrap_untrusted_chunks([(str(c.chunk_id), c.excerpt) for c in citations])
    base_prompt = (
        agent.system_prompt
        if agent is not None
        else "Eres Aether, un asistente tecnico preciso que cita sus fuentes verificables."
    )
    system_prompt = build_rag_system_prompt(base_prompt, untrusted)
    settings = get_settings()
    vault = KeyVault(settings.encryption_keys, settings.active_encryption_key_id)
    run_id_str = str(run.id)
    cancel_event = cancel_registry.register(run_id_str)

    reply_text, effective_kind, degraded = await execute_provider_stream(
        provider=provider,
        fallback_provider=fallback_provider,
        vault=vault,
        model_name=payload.model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": payload.prompt},
        ],
        cancel_event=cancel_event,
        prompt=payload.prompt,
        citations=citations,
    )

    tokens_in = max(1, len(payload.prompt.split()))
    tokens_out = max(1, len(reply_text.split()))
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    assistant_msg = Message(
        conversation_id=conv.id,
        workspace_id=workspace.id,
        role="assistant",
        content=reply_text,
    )
    db.add(assistant_msg)
    run.provider_kind = effective_kind
    run.tokens_in = tokens_in
    run.tokens_out = tokens_out
    run.cost_usd = 0.0
    run.latency_ms = latency_ms
    run.status = "degraded" if degraded else "completed"
    run.finished_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(assistant_msg)

    RUNS_TOTAL.labels(provider_kind=effective_kind, status=run.status).inc()
    RUN_TOKENS.labels(direction="in").inc(tokens_in)
    RUN_TOKENS.labels(direction="out").inc(tokens_out)

    msg_id_str = str(assistant_msg.id)
    citation_payloads = [
        {
            "chunk_id": str(c.chunk_id),
            "document_id": str(c.document_id),
            "filename": c.filename,
            "page": c.page_number,
            "excerpt": c.excerpt,
        }
        for c in citations
    ]

    async def event_generator() -> AsyncIterator[str]:
        try:
            yield _sse(
                "trace",
                {
                    "run_id": run_id_str,
                    "provider_kind": effective_kind,
                    "model_name": payload.model_name,
                    "degraded": degraded,
                },
            )
            for cit in citation_payloads:
                yield _sse("citation", cit)
            for word in reply_text.split(" "):
                if cancel_event.is_set():
                    yield _sse("cancelled", {"run_id": run_id_str, "reason": "user_requested"})
                    return
                yield _sse("token", {"run_id": run_id_str, "delta": word + " "})
            yield _sse(
                "usage",
                {
                    "tokens_in": tokens_in,
                    "tokens_out": tokens_out,
                    "cost_usd": 0.0,
                    "latency_ms": latency_ms,
                },
            )
            yield _sse("done", {"run_id": run_id_str, "message_id": msg_id_str})
        finally:
            cancel_registry.cleanup(run_id_str)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.post(
    "/runs/{run_id}/cancel",
    dependencies=[Depends(require_csrf)],
)
async def cancel_run(
    run_id: uuid.UUID,
    _workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
) -> dict[str, Any]:
    cancelled = cancel_registry.cancel(str(run_id))
    return {"run_id": str(run_id), "cancelled": cancelled}
