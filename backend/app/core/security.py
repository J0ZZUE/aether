"""Primitivas de seguridad: Argon2id, JWT, AES-256-GCM y bloqueo SSRF post-DNS."""

from __future__ import annotations

import base64
import hashlib
import ipaddress
import os
import secrets
import socket
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlparse

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def create_access_token(
    *,
    subject: str,
    secret: str,
    expires_minutes: int = 15,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=expires_minutes)).timestamp()),
        "type": "access",
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, secret, algorithm="HS256")


def decode_access_token(token: str, *, secret: str) -> dict[str, Any]:
    decoded: dict[str, Any] = jwt.decode(token, secret, algorithms=["HS256"])
    return decoded


def generate_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def mask_secret(secret: str) -> str:
    if len(secret) <= 4:
        return "****"
    return f"{secret[:3]}...{secret[-4:]}" if len(secret) > 7 else f"...{secret[-4:]}"


@dataclass(frozen=True)
class EncryptedSecret:
    key_id: str
    nonce_b64: str
    ciphertext_b64: str


class KeyVault:
    """Cifrado AES-256-GCM con soporte multi-clave para rotacion sin downtime."""

    def __init__(self, keys_spec: str, active_key_id: str) -> None:
        self._keys: dict[str, bytes] = {}
        for item in keys_spec.split(","):
            item = item.strip()
            if not item:
                continue
            key_id, key_b64 = item.split(":", 1)
            raw = base64.b64decode(key_b64)
            if len(raw) != 32:
                raise ValueError(f"La clave '{key_id}' debe tener exactamente 32 bytes.")
            self._keys[key_id] = raw
        if active_key_id not in self._keys:
            raise ValueError(f"active_key_id '{active_key_id}' no esta presente en keys_spec.")
        self._active_key_id = active_key_id

    @property
    def active_key_id(self) -> str:
        return self._active_key_id

    def encrypt(self, plaintext: str) -> EncryptedSecret:
        nonce = os.urandom(12)
        aesgcm = AESGCM(self._keys[self._active_key_id])
        ct = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        return EncryptedSecret(
            key_id=self._active_key_id,
            nonce_b64=base64.b64encode(nonce).decode("ascii"),
            ciphertext_b64=base64.b64encode(ct).decode("ascii"),
        )

    def decrypt(self, secret: EncryptedSecret) -> str:
        if secret.key_id not in self._keys:
            raise KeyError(f"No existe la clave de descifrado '{secret.key_id}'.")
        nonce = base64.b64decode(secret.nonce_b64)
        ct = base64.b64decode(secret.ciphertext_b64)
        aesgcm = AESGCM(self._keys[secret.key_id])
        return aesgcm.decrypt(nonce, ct, None).decode("utf-8")


def _is_forbidden_ip(ip_str: str) -> bool:
    ip = ipaddress.ip_address(ip_str)
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_outbound_url(
    url: str,
    *,
    allowed_internal_hosts: frozenset[str] = frozenset(),
    resolve_dns: bool = True,
) -> str:
    """Valida URL saliente bloqueando SSRF (IP literal y resolucion post-DNS)."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Solo se permiten esquemas http o https.")
    host = (parsed.hostname or "").lower()
    if not host:
        raise ValueError("La URL no contiene un hostname valido.")
    if host in allowed_internal_hosts:
        return url

    # Validar si es una IP literal
    try:
        if _is_forbidden_ip(host):
            raise ValueError(f"Host bloqueado por politica SSRF: {host}")
        return url
    except ValueError as exc:
        if "SSRF" in str(exc):
            raise

    if resolve_dns:
        infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))
        for info in infos:
            resolved_ip = str(info[4][0])
            if _is_forbidden_ip(resolved_ip):
                raise ValueError(f"Host '{host}' resuelve a IP bloqueada ({resolved_ip}).")

    return url
