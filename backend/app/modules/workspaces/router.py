"""Endpoints de Espacios, Miembros, Carpetas y Colecciones (/api/v1/workspaces)."""

from __future__ import annotations

import re
import uuid

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AetherError
from app.db.session import get_db_session
from app.models.identity import User
from app.models.workspace import (
    Collection,
    Folder,
    Workspace,
    WorkspaceMember,
    WorkspaceRole,
)
from app.modules.identity.deps import get_current_user, record_audit, require_csrf
from app.modules.workspaces.deps import require_workspace_access
from app.modules.workspaces.schemas import (
    CollectionCreate,
    CollectionPublic,
    FolderCreate,
    FolderPublic,
    MemberAddRequest,
    MemberPublic,
    WorkspaceCreate,
    WorkspacePublic,
)

router = APIRouter(prefix="/workspaces", tags=["workspaces"])

WRITE_ROLES = {WorkspaceRole.WORKSPACE_ADMIN, WorkspaceRole.MEMBER}
ADMIN_ROLES = {WorkspaceRole.WORKSPACE_ADMIN}


def _slugify(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "workspace"
    return f"{base}-{uuid.uuid4().hex[:6]}"


@router.get("", response_model=list[WorkspacePublic])
async def list_workspaces(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> list[WorkspacePublic]:
    if current_user.is_super_admin:
        result = await db.execute(select(Workspace).order_by(Workspace.created_at.desc()))
    else:
        result = await db.execute(
            select(Workspace)
            .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
            .where(WorkspaceMember.user_id == current_user.id)
            .order_by(Workspace.created_at.desc())
        )
    return [WorkspacePublic.model_validate(w) for w in result.scalars().all()]


@router.post(
    "",
    response_model=WorkspacePublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def create_workspace(
    payload: WorkspaceCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> WorkspacePublic:
    ws = Workspace(
        name=payload.name.strip(),
        slug=_slugify(payload.name),
        description=payload.description,
        created_by=current_user.id,
    )
    db.add(ws)
    await db.flush()
    db.add(
        WorkspaceMember(
            workspace_id=ws.id,
            user_id=current_user.id,
            role=WorkspaceRole.WORKSPACE_ADMIN.value,
        )
    )
    await db.commit()
    await db.refresh(ws)
    await record_audit(
        db,
        action="workspace.create",
        resource_type="workspace",
        actor_user_id=current_user.id,
        workspace_id=ws.id,
        resource_id=str(ws.id),
        ip_address=request.client.host if request.client else None,
    )
    return WorkspacePublic.model_validate(ws)


@router.get("/{workspace_id}", response_model=WorkspacePublic)
async def get_workspace(
    workspace: Workspace = Depends(require_workspace_access()),
) -> WorkspacePublic:
    return WorkspacePublic.model_validate(workspace)


@router.get("/{workspace_id}/members", response_model=list[MemberPublic])
async def list_members(
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[MemberPublic]:
    stmt = (
        select(WorkspaceMember, User)
        .join(User, User.id == WorkspaceMember.user_id)
        .where(WorkspaceMember.workspace_id == workspace.id)
    )
    rows = (await db.execute(stmt)).all()
    return [
        MemberPublic(
            id=m.id,
            workspace_id=m.workspace_id,
            user_id=u.id,
            email=u.email,
            full_name=u.full_name,
            role=m.role,
        )
        for m, u in rows
    ]


@router.post(
    "/{workspace_id}/members",
    response_model=MemberPublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def add_or_update_member(
    payload: MemberAddRequest,
    request: Request,
    workspace: Workspace = Depends(require_workspace_access(ADMIN_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> MemberPublic:
    email = payload.email.lower()
    user = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
    if user is None:
        raise AetherError(
            status=404,
            title="Usuario no encontrado",
            detail="No existe un usuario con ese correo electronico.",
            error_type="https://aether.local/errors/user-not-found",
        )
    membership = (
        await db.execute(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace.id,
                WorkspaceMember.user_id == user.id,
            )
        )
    ).scalar_one_or_none()
    if membership is None:
        membership = WorkspaceMember(
            workspace_id=workspace.id,
            user_id=user.id,
            role=payload.role.value,
        )
        db.add(membership)
    else:
        membership.role = payload.role.value
    await db.commit()
    await db.refresh(membership)
    await record_audit(
        db,
        action="workspace.member_upsert",
        resource_type="workspace_member",
        actor_user_id=current_user.id,
        workspace_id=workspace.id,
        resource_id=str(user.id),
        metadata={"role": payload.role.value},
        ip_address=request.client.host if request.client else None,
    )
    return MemberPublic(
        id=membership.id,
        workspace_id=workspace.id,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=membership.role,
    )


@router.get("/{workspace_id}/folders", response_model=list[FolderPublic])
async def list_folders(
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[FolderPublic]:
    result = await db.execute(
        select(Folder)
        .where(Folder.workspace_id == workspace.id)
        .order_by(Folder.created_at.asc())
    )
    return [FolderPublic.model_validate(f) for f in result.scalars().all()]


@router.post(
    "/{workspace_id}/folders",
    response_model=FolderPublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def create_folder(
    payload: FolderCreate,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> FolderPublic:
    if payload.parent_id is not None:
        parent = (
            await db.execute(
                select(Folder).where(
                    Folder.id == payload.parent_id,
                    Folder.workspace_id == workspace.id,
                )
            )
        ).scalar_one_or_none()
        if parent is None:
            raise AetherError(
                status=404,
                title="Carpeta padre no encontrada",
                detail="La carpeta padre no pertenece a este espacio.",
                error_type="https://aether.local/errors/not-found",
            )
    folder = Folder(
        workspace_id=workspace.id,
        parent_id=payload.parent_id,
        name=payload.name.strip(),
        created_by=current_user.id,
    )
    db.add(folder)
    await db.commit()
    await db.refresh(folder)
    return FolderPublic.model_validate(folder)


@router.get("/{workspace_id}/collections", response_model=list[CollectionPublic])
async def list_collections(
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[CollectionPublic]:
    result = await db.execute(
        select(Collection)
        .where(Collection.workspace_id == workspace.id)
        .order_by(Collection.created_at.asc())
    )
    return [CollectionPublic.model_validate(c) for c in result.scalars().all()]


@router.post(
    "/{workspace_id}/collections",
    response_model=CollectionPublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def create_collection(
    payload: CollectionCreate,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> CollectionPublic:
    if payload.folder_id is not None:
        folder = (
            await db.execute(
                select(Folder).where(
                    Folder.id == payload.folder_id,
                    Folder.workspace_id == workspace.id,
                )
            )
        ).scalar_one_or_none()
        if folder is None:
            raise AetherError(
                status=404,
                title="Carpeta no encontrada",
                detail="La carpeta indicada no pertenece a este espacio.",
                error_type="https://aether.local/errors/not-found",
            )
    col = Collection(
        workspace_id=workspace.id,
        folder_id=payload.folder_id,
        name=payload.name.strip(),
        description=payload.description,
        embedding_model=payload.embedding_model,
        embedding_dim=payload.embedding_dim,
        created_by=current_user.id,
    )
    db.add(col)
    await db.commit()
    await db.refresh(col)
    return CollectionPublic.model_validate(col)
