"""Dependencia de autorizacion RBAC y aislamiento estricto por workspace_id."""

from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AetherError
from app.db.session import get_db_session
from app.models.identity import User
from app.models.workspace import Workspace, WorkspaceMember, WorkspaceRole
from app.modules.identity.deps import get_current_user, record_audit


def require_workspace_access(
    allowed_roles: set[WorkspaceRole] | None = None,
) -> Callable[..., Awaitable[Workspace]]:
    async def _dependency(
        workspace_id: uuid.UUID,
        request: Request,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db_session),
    ) -> Workspace:
        ws_result = await db.execute(select(Workspace).where(Workspace.id == workspace_id))
        workspace = ws_result.scalar_one_or_none()
        if workspace is None:
            raise AetherError(
                status=404,
                title="Espacio no encontrado",
                detail="El espacio solicitado no existe.",
                error_type="https://aether.local/errors/not-found",
            )

        if current_user.is_super_admin:
            return workspace

        mem_result = await db.execute(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == current_user.id,
            )
        )
        membership = mem_result.scalar_one_or_none()
        if membership is None or (
            allowed_roles is not None
            and WorkspaceRole(membership.role) not in allowed_roles
        ):
            await record_audit(
                db,
                action="security.denied",
                resource_type="workspace",
                actor_user_id=current_user.id,
                workspace_id=workspace_id,
                resource_id=str(workspace_id),
                metadata={"path": str(request.url.path), "method": request.method},
                ip_address=request.client.host if request.client else None,
            )
            raise AetherError(
                status=403,
                title="Sin permisos",
                detail="No tienes permisos para acceder a este recurso en el espacio.",
                error_type="https://aether.local/errors/forbidden",
            )
        return workspace

    return _dependency
