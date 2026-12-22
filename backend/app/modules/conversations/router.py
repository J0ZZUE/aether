"""Endpoints de Conversaciones, streaming SSE y cancelacion cooperativa."""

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

from app.core.errors import AetherError
from app.db.session import get_db_session
from app.models.admin import WorkspaceQuota
from app.models.conversation import Conversation, Message, Run, RunCitation
from app.models.identity import User
from app.models.workspace import Workspace, WorkspaceRole
from app.modules.conversations.cancel import cancel_registry
from app.modules.conversations.schemas import (
    ConversationCreate,
    ConversationPublic,
    MessagePublic,
    RunStreamRequest,
)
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

    # Verificacion de cuota FinOps diaria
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

    if citations:
        reply_text = (
            f"Respuesta basada en {len(citations)} referencia(s) verificada(s) "
            f"del espacio ({citations[0].filename})."
        )
    else:
        reply_text = f"Respuesta local procesada para: {payload.prompt[:120]}"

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
    run.tokens_in = tokens_in
    run.tokens_out = tokens_out
    run.cost_usd = 0.0
    run.latency_ms = latency_ms
    run.status = "completed"
    run.finished_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(assistant_msg)

    run_id_str = str(run.id)
    msg_id_str = str(assistant_msg.id)
    cancel_event = cancel_registry.register(run_id_str)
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
            for cit in citation_payloads:
                yield _sse("citation", cit)
            for word in reply_text.split():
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
