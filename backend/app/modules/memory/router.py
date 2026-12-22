"""Endpoints de Memoria persistente (/api/v1/workspaces/{workspace_id}/memories)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AetherError
from app.db.session import get_db_session
from app.models.identity import User
from app.models.memory import MemoryEntry
from app.models.workspace import Workspace, WorkspaceRole
from app.modules.identity.deps import get_current_user, require_csrf
from app.modules.memory.schemas import MemoryCreate, MemoryPublic
from app.modules.workspaces.deps import require_workspace_access

router = APIRouter(prefix="/workspaces/{workspace_id}/memories", tags=["memory"])
WRITE_ROLES = {WorkspaceRole.WORKSPACE_ADMIN, WorkspaceRole.MEMBER}


@router.get("", response_model=list[MemoryPublic])
async def list_memories(
    workspace: Workspace = Depends(require_workspace_access()),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> list[MemoryPublic]:
    rows = (
        await db.execute(
            select(MemoryEntry)
            .where(
                MemoryEntry.workspace_id == workspace.id,
                MemoryEntry.user_id == current_user.id,
            )
            .order_by(MemoryEntry.created_at.desc())
        )
    ).scalars().all()
    return [MemoryPublic.model_validate(m) for m in rows]


@router.post(
    "",
    response_model=MemoryPublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def create_memory(
    payload: MemoryCreate,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> MemoryPublic:
    entry = MemoryEntry(
        workspace_id=workspace.id,
        user_id=current_user.id,
        scope=payload.scope,
        key=payload.key.strip(),
        content=payload.content.strip(),
        is_active=True,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return MemoryPublic.model_validate(entry)


@router.delete(
    "/{memory_id}",
    status_code=204,
    dependencies=[Depends(require_csrf)],
)
async def delete_memory(
    memory_id: uuid.UUID,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> None:
    entry = (
        await db.execute(
            select(MemoryEntry).where(
                MemoryEntry.id == memory_id,
                MemoryEntry.workspace_id == workspace.id,
                MemoryEntry.user_id == current_user.id,
            )
        )
    ).scalar_one_or_none()
    if entry is None:
        raise AetherError(
            status=404,
            title="Memoria no encontrada",
            detail="El registro de memoria no existe para este usuario.",
            error_type="https://aether.local/errors/not-found",
        )
    await db.delete(entry)
    await db.commit()
