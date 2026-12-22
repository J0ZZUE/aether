"""Endpoints de Proveedores y Modelos (/api/v1/workspaces/{workspace_id}/providers)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Request
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.errors import AetherError
from app.core.security import KeyVault, mask_secret, validate_outbound_url
from app.db.session import get_db_session
from app.models.identity import User
from app.models.provider import ModelConfig, ModelProvider
from app.models.workspace import Workspace, WorkspaceRole
from app.modules.identity.deps import get_current_user, record_audit, require_csrf
from app.modules.providers.schemas import (
    ModelConfigCreate,
    ModelConfigPublic,
    ProviderCreate,
    ProviderPublic,
)
from app.modules.workspaces.deps import require_workspace_access

router = APIRouter(prefix="/workspaces/{workspace_id}/providers", tags=["providers"])
ADMIN_ROLES = {WorkspaceRole.WORKSPACE_ADMIN}


@router.get("", response_model=list[ProviderPublic])
async def list_providers(
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[ProviderPublic]:
    stmt = (
        select(ModelProvider)
        .where(
            or_(
                ModelProvider.workspace_id == workspace.id,
                ModelProvider.workspace_id.is_(None),
            )
        )
        .order_by(ModelProvider.created_at.desc())
    )
    rows = (await db.execute(stmt)).scalars().all()
    return [ProviderPublic.model_validate(p) for p in rows]


@router.post(
    "",
    response_model=ProviderPublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def create_provider(
    payload: ProviderCreate,
    request: Request,
    workspace: Workspace = Depends(require_workspace_access(ADMIN_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> ProviderPublic:
    settings = get_settings()
    try:
        safe_url = validate_outbound_url(
            payload.base_url,
            allowed_internal_hosts=settings.allowed_internal_hosts_set,
            resolve_dns=(settings.env not in {"test"}),
        )
    except ValueError as exc:
        raise AetherError(
            status=422,
            title="URL de proveedor bloqueada",
            detail=str(exc),
            error_type="https://aether.local/errors/ssrf-blocked",
        ) from exc

    encrypted_dict: dict[str, str] | None = None
    masked: str | None = None
    if payload.api_key:
        vault = KeyVault(settings.encryption_keys, settings.active_encryption_key_id)
        enc = vault.encrypt(payload.api_key)
        encrypted_dict = {
            "key_id": enc.key_id,
            "nonce_b64": enc.nonce_b64,
            "ciphertext_b64": enc.ciphertext_b64,
        }
        masked = mask_secret(payload.api_key)

    provider = ModelProvider(
        workspace_id=workspace.id,
        name=payload.name.strip(),
        kind=payload.kind.value,
        base_url=safe_url.rstrip("/"),
        api_key_encrypted=encrypted_dict,
        api_key_masked=masked,
        is_default_fallback=payload.is_default_fallback,
        created_by=current_user.id,
    )
    db.add(provider)
    await db.commit()
    await db.refresh(provider)

    await record_audit(
        db,
        action="provider.create",
        resource_type="model_provider",
        actor_user_id=current_user.id,
        workspace_id=workspace.id,
        resource_id=str(provider.id),
        metadata={"kind": provider.kind, "name": provider.name},
        ip_address=request.client.host if request.client else None,
    )
    return ProviderPublic.model_validate(provider)


@router.get("/{provider_id}/models", response_model=list[ModelConfigPublic])
async def list_models(
    provider_id: uuid.UUID,
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[ModelConfigPublic]:
    provider = (
        await db.execute(
            select(ModelProvider).where(
                ModelProvider.id == provider_id,
                or_(
                    ModelProvider.workspace_id == workspace.id,
                    ModelProvider.workspace_id.is_(None),
                ),
            )
        )
    ).scalar_one_or_none()
    if provider is None:
        raise AetherError(
            status=404,
            title="Proveedor no encontrado",
            detail="El proveedor no existe en este espacio.",
            error_type="https://aether.local/errors/not-found",
        )
    rows = (
        await db.execute(
            select(ModelConfig)
            .where(ModelConfig.provider_id == provider.id, ModelConfig.is_enabled.is_(True))
            .order_by(ModelConfig.created_at.asc())
        )
    ).scalars().all()
    return [ModelConfigPublic.model_validate(m) for m in rows]


@router.post(
    "/{provider_id}/models",
    response_model=ModelConfigPublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def create_model(
    provider_id: uuid.UUID,
    payload: ModelConfigCreate,
    workspace: Workspace = Depends(require_workspace_access(ADMIN_ROLES)),
    db: AsyncSession = Depends(get_db_session),
) -> ModelConfigPublic:
    provider = (
        await db.execute(
            select(ModelProvider).where(
                ModelProvider.id == provider_id,
                ModelProvider.workspace_id == workspace.id,
            )
        )
    ).scalar_one_or_none()
    if provider is None:
        raise AetherError(
            status=404,
            title="Proveedor no encontrado",
            detail="El proveedor no existe en este espacio.",
            error_type="https://aether.local/errors/not-found",
        )
    model = ModelConfig(
        provider_id=provider.id,
        model_name=payload.model_name.strip(),
        display_name=payload.display_name.strip(),
        capabilities=payload.capabilities,
        context_window=payload.context_window,
        input_cost_per_1m=payload.input_cost_per_1m,
        output_cost_per_1m=payload.output_cost_per_1m,
    )
    db.add(model)
    await db.commit()
    await db.refresh(model)
    return ModelConfigPublic.model_validate(model)
