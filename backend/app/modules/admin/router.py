"""Endpoints de Administracion (/api/v1/workspaces/{workspace_id}/admin)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.models.admin import WorkspaceQuota
from app.models.audit import AuditLog
from app.models.conversation import Run
from app.models.workspace import Workspace, WorkspaceRole
from app.modules.admin.schemas import AuditLogPublic, QuotaPublic, QuotaUpdate, UsageSummary
from app.modules.identity.deps import require_csrf
from app.modules.workspaces.deps import require_workspace_access

router = APIRouter(prefix="/workspaces/{workspace_id}/admin", tags=["admin"])
ADMIN_ROLES = {WorkspaceRole.WORKSPACE_ADMIN}


@router.get("/quota", response_model=QuotaPublic)
async def get_quota(
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> QuotaPublic:
    quota = (
        await db.execute(
            select(WorkspaceQuota).where(WorkspaceQuota.workspace_id == workspace.id)
        )
    ).scalar_one_or_none()
    if quota is None:
        return QuotaPublic(
            workspace_id=workspace.id,
            max_tokens_daily=100_000,
            max_tokens_monthly=2_000_000,
            max_cost_usd_monthly=25.0,
            fallback_to_local=True,
        )
    return QuotaPublic.model_validate(quota)


@router.put(
    "/quota",
    response_model=QuotaPublic,
    dependencies=[Depends(require_csrf)],
)
async def update_quota(
    payload: QuotaUpdate,
    workspace: Workspace = Depends(require_workspace_access(ADMIN_ROLES)),
    db: AsyncSession = Depends(get_db_session),
) -> QuotaPublic:
    quota = (
        await db.execute(
            select(WorkspaceQuota).where(WorkspaceQuota.workspace_id == workspace.id)
        )
    ).scalar_one_or_none()
    if quota is None:
        quota = WorkspaceQuota(
            workspace_id=workspace.id,
            max_tokens_daily=payload.max_tokens_daily,
            max_tokens_monthly=payload.max_tokens_monthly,
            max_cost_usd_monthly=payload.max_cost_usd_monthly,
            fallback_to_local=payload.fallback_to_local,
        )
        db.add(quota)
    else:
        quota.max_tokens_daily = payload.max_tokens_daily
        quota.max_tokens_monthly = payload.max_tokens_monthly
        quota.max_cost_usd_monthly = payload.max_cost_usd_monthly
        quota.fallback_to_local = payload.fallback_to_local
    await db.commit()
    await db.refresh(quota)
    return QuotaPublic.model_validate(quota)


@router.get("/usage", response_model=UsageSummary)
async def get_usage(
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> UsageSummary:
    stmt = select(
        func.count(Run.id),
        func.coalesce(func.sum(Run.tokens_in), 0),
        func.coalesce(func.sum(Run.tokens_out), 0),
        func.coalesce(func.sum(Run.cost_usd), 0.0),
    ).where(Run.workspace_id == workspace.id)
    row = (await db.execute(stmt)).one()
    return UsageSummary(
        workspace_id=workspace.id,
        total_runs=int(row[0]),
        tokens_in=int(row[1]),
        tokens_out=int(row[2]),
        total_cost_usd=float(row[3]),
    )


@router.get("/audit-logs", response_model=list[AuditLogPublic])
async def list_audit_logs(
    workspace: Workspace = Depends(require_workspace_access(ADMIN_ROLES)),
    db: AsyncSession = Depends(get_db_session),
) -> list[AuditLogPublic]:
    rows = (
        await db.execute(
            select(AuditLog)
            .where(AuditLog.workspace_id == workspace.id)
            .order_by(AuditLog.created_at.desc())
            .limit(100)
        )
    ).scalars().all()
    return [AuditLogPublic.model_validate(r) for r in rows]
