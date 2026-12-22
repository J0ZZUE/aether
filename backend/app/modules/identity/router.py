"""Endpoints de autenticacion y gestion de sesiones (/api/v1/auth)."""

from __future__ import annotations

import secrets
import uuid
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.errors import AetherError
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.db.session import get_db_session
from app.models.identity import Session as UserSession
from app.models.identity import User
from app.models.workspace import Workspace, WorkspaceMember, WorkspaceRole
from app.modules.identity.deps import (
    REFRESH_COOKIE,
    clear_auth_cookies,
    get_current_user,
    record_audit,
    require_csrf,
    set_auth_cookies,
)
from app.modules.identity.schemas import (
    AuthResponse,
    LoginRequest,
    RegisterRequest,
    UserPublic,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


def _as_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


@router.post("/register", response_model=AuthResponse, status_code=201)
async def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db_session),
) -> AuthResponse:
    settings = get_settings()
    email = payload.email.lower()
    existing = await db.execute(select(User).where(User.email == email))
    if existing.scalar_one_or_none() is not None:
        raise AetherError(
            status=409,
            title="Correo ya registrado",
            detail="Ya existe una cuenta con ese correo electronico.",
            error_type="https://aether.local/errors/email-exists",
        )

    user_count = (await db.execute(select(func.count()).select_from(User))).scalar_one()
    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        is_super_admin=(user_count == 0),
    )
    db.add(user)
    await db.flush()

    workspace = Workspace(
        name="Personal",
        slug=f"personal-{uuid.uuid4().hex[:8]}",
        description="Espacio inicial creado automaticamente.",
        created_by=user.id,
    )
    db.add(workspace)
    await db.flush()

    db.add(
        WorkspaceMember(
            workspace_id=workspace.id,
            user_id=user.id,
            role=WorkspaceRole.WORKSPACE_ADMIN.value,
        )
    )

    refresh_token = generate_refresh_token()
    session_row = UserSession(
        user_id=user.id,
        refresh_token_hash=hash_refresh_token(refresh_token),
        user_agent=request.headers.get("user-agent"),
        ip_address=_client_ip(request),
        expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_days),
    )
    db.add(session_row)
    await db.commit()
    await db.refresh(user)

    access_token = create_access_token(
        subject=str(user.id),
        secret=settings.jwt_secret,
        expires_minutes=settings.access_token_minutes,
    )
    csrf_token = secrets.token_urlsafe(24)
    set_auth_cookies(
        response,
        access_token=access_token,
        refresh_token=refresh_token,
        csrf_token=csrf_token,
        settings=settings,
    )
    await record_audit(
        db,
        action="auth.register",
        resource_type="user",
        actor_user_id=user.id,
        workspace_id=workspace.id,
        resource_id=str(user.id),
        ip_address=_client_ip(request),
    )
    return AuthResponse(user=UserPublic.model_validate(user), csrf_token=csrf_token)


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db_session),
) -> AuthResponse:
    settings = get_settings()
    email = payload.email.lower()
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active or not verify_password(
        payload.password, user.password_hash
    ):
        raise AetherError(
            status=401,
            title="Credenciales invalidas",
            detail="El correo o la contrasena no son correctos.",
            error_type="https://aether.local/errors/invalid-credentials",
        )

    refresh_token = generate_refresh_token()
    db.add(
        UserSession(
            user_id=user.id,
            refresh_token_hash=hash_refresh_token(refresh_token),
            user_agent=request.headers.get("user-agent"),
            ip_address=_client_ip(request),
            expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_days),
        )
    )
    await db.commit()

    access_token = create_access_token(
        subject=str(user.id),
        secret=settings.jwt_secret,
        expires_minutes=settings.access_token_minutes,
    )
    csrf_token = secrets.token_urlsafe(24)
    set_auth_cookies(
        response,
        access_token=access_token,
        refresh_token=refresh_token,
        csrf_token=csrf_token,
        settings=settings,
    )
    await record_audit(
        db,
        action="auth.login",
        resource_type="user",
        actor_user_id=user.id,
        resource_id=str(user.id),
        ip_address=_client_ip(request),
    )
    return AuthResponse(user=UserPublic.model_validate(user), csrf_token=csrf_token)


@router.post("/refresh", response_model=AuthResponse, dependencies=[Depends(require_csrf)])
async def refresh_session(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db_session),
) -> AuthResponse:
    settings = get_settings()
    raw_refresh = request.cookies.get(REFRESH_COOKIE)
    if not raw_refresh:
        raise AetherError(
            status=401,
            title="Refresh token ausente",
            detail="No se encontro una sesion renovable.",
            error_type="https://aether.local/errors/invalid-refresh",
        )

    token_hash = hash_refresh_token(raw_refresh)
    result = await db.execute(
        select(UserSession).where(UserSession.refresh_token_hash == token_hash)
    )
    session_row = result.scalar_one_or_none()
    now = datetime.now(UTC)
    if (
        session_row is None
        or session_row.revoked_at is not None
        or _as_utc(session_row.expires_at) <= now
    ):
        raise AetherError(
            status=401,
            title="Sesion invalida o revocada",
            detail="El refresh token no es valido o ya fue utilizado.",
            error_type="https://aether.local/errors/invalid-refresh",
        )

    user_result = await db.execute(select(User).where(User.id == session_row.user_id))
    user = user_result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise AetherError(
            status=401,
            title="Usuario no disponible",
            detail="La cuenta asociada no esta activa.",
            error_type="https://aether.local/errors/unauthorized",
        )

    # Rotacion de refresh token
    session_row.revoked_at = now
    new_refresh = generate_refresh_token()
    db.add(
        UserSession(
            user_id=user.id,
            refresh_token_hash=hash_refresh_token(new_refresh),
            user_agent=request.headers.get("user-agent"),
            ip_address=_client_ip(request),
            expires_at=now + timedelta(days=settings.refresh_token_days),
        )
    )
    await db.commit()

    access_token = create_access_token(
        subject=str(user.id),
        secret=settings.jwt_secret,
        expires_minutes=settings.access_token_minutes,
    )
    csrf_token = secrets.token_urlsafe(24)
    set_auth_cookies(
        response,
        access_token=access_token,
        refresh_token=new_refresh,
        csrf_token=csrf_token,
        settings=settings,
    )
    return AuthResponse(user=UserPublic.model_validate(user), csrf_token=csrf_token)


@router.post("/logout", status_code=204, dependencies=[Depends(require_csrf)])
async def logout(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db_session),
) -> None:
    raw_refresh = request.cookies.get(REFRESH_COOKIE)
    if raw_refresh:
        token_hash = hash_refresh_token(raw_refresh)
        result = await db.execute(
            select(UserSession).where(UserSession.refresh_token_hash == token_hash)
        )
        session_row = result.scalar_one_or_none()
        if session_row is not None and session_row.revoked_at is None:
            session_row.revoked_at = datetime.now(UTC)
            await db.commit()
    clear_auth_cookies(response)


@router.get("/me", response_model=UserPublic)
async def get_me(current_user: User = Depends(get_current_user)) -> UserPublic:
    return UserPublic.model_validate(current_user)
