"""Dependencias de autenticacion, cookies HttpOnly, CSRF y auditoria."""

from __future__ import annotations

import secrets
import uuid
from typing import Any

import jwt
from fastapi import Depends, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.errors import AetherError
from app.core.security import decode_access_token
from app.db.session import get_db_session
from app.models.audit import AuditLog
from app.models.identity import User

ACCESS_COOKIE = "aether_access"
REFRESH_COOKIE = "aether_refresh"
CSRF_COOKIE = "aether_csrf"
CSRF_HEADER = "X-CSRF-Token"


def set_auth_cookies(
    response: Response,
    *,
    access_token: str,
    refresh_token: str,
    csrf_token: str,
    settings: Settings,
) -> None:
    secure = settings.env != "development" and settings.env != "test"
    response.set_cookie(
        ACCESS_COOKIE,
        access_token,
        httponly=True,
        secure=secure,
        samesite="lax",
        max_age=settings.access_token_minutes * 60,
        path="/",
    )
    response.set_cookie(
        REFRESH_COOKIE,
        refresh_token,
        httponly=True,
        secure=secure,
        samesite="lax",
        max_age=settings.refresh_token_days * 86400,
        path="/api/v1/auth",
    )
    response.set_cookie(
        CSRF_COOKIE,
        csrf_token,
        httponly=False,
        secure=secure,
        samesite="lax",
        max_age=settings.refresh_token_days * 86400,
        path="/",
    )


def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(ACCESS_COOKIE, path="/")
    response.delete_cookie(REFRESH_COOKIE, path="/api/v1/auth")
    response.delete_cookie(CSRF_COOKIE, path="/")


def _extract_access_token(request: Request) -> str | None:
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        return auth_header[7:].strip()
    return request.cookies.get(ACCESS_COOKIE)


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db_session),
) -> User:
    settings = get_settings()
    token = _extract_access_token(request)
    if not token:
        raise AetherError(
            status=401,
            title="No autenticado",
            detail="Se requiere una sesion valida para acceder a este recurso.",
            error_type="https://aether.local/errors/unauthorized",
        )
    try:
        claims = decode_access_token(token, secret=settings.jwt_secret)
        user_id = uuid.UUID(str(claims["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise AetherError(
            status=401,
            title="Token invalido o expirado",
            detail="La sesion no es valida o ha expirado.",
            error_type="https://aether.local/errors/invalid-token",
        ) from exc

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise AetherError(
            status=401,
            title="Usuario no disponible",
            detail="La cuenta no existe o se encuentra desactivada.",
            error_type="https://aether.local/errors/unauthorized",
        )
    return user


async def require_csrf(request: Request) -> None:
    """Exige patron double-submit CSRF cuando se autentica mediante cookies."""
    has_auth_cookie = (
        ACCESS_COOKIE in request.cookies or REFRESH_COOKIE in request.cookies
    )
    if not has_auth_cookie:
        return
    cookie_token = request.cookies.get(CSRF_COOKIE)
    header_token = request.headers.get(CSRF_HEADER)
    if (
        not cookie_token
        or not header_token
        or not secrets.compare_digest(cookie_token, header_token)
    ):
        raise AetherError(
            status=403,
            title="Verificacion CSRF fallida",
            detail="Falta o no coincide el token X-CSRF-Token.",
            error_type="https://aether.local/errors/csrf-failed",
        )


async def record_audit(
    db: AsyncSession,
    *,
    action: str,
    resource_type: str,
    actor_user_id: uuid.UUID | None = None,
    workspace_id: uuid.UUID | None = None,
    resource_id: str | None = None,
    metadata: dict[str, Any] | None = None,
    ip_address: str | None = None,
) -> None:
    entry = AuditLog(
        workspace_id=workspace_id,
        actor_user_id=actor_user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        metadata_json=metadata or {},
        ip_address=ip_address,
    )
    db.add(entry)
    await db.commit()
