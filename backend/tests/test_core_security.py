"""Pruebas unitarias de primitivas de seguridad de Aether."""

from __future__ import annotations

import base64

import pytest

from app.core.security import (
    KeyVault,
    create_access_token,
    decode_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    mask_secret,
    validate_outbound_url,
    verify_password,
)


def test_argon2id_password_hashing() -> None:
    hashed = hash_password("S3cur3-P@ssw0rd!")
    assert hashed.startswith("$argon2id$")
    assert verify_password("S3cur3-P@ssw0rd!", hashed) is True
    assert verify_password("wrong", hashed) is False


def test_jwt_access_token_roundtrip() -> None:
    secret = "test-secret-with-at-least-32-bytes-length"
    token = create_access_token(
        subject="user-123",
        secret=secret,
        expires_minutes=15,
        extra_claims={"role": "workspace_admin"},
    )
    claims = decode_access_token(token, secret=secret)
    assert claims["sub"] == "user-123"
    assert claims["role"] == "workspace_admin"
    assert claims["type"] == "access"


def test_refresh_token_hashing() -> None:
    raw = generate_refresh_token()
    assert len(raw) >= 40
    assert hash_refresh_token(raw) != raw
    assert len(hash_refresh_token(raw)) == 64


def test_key_vault_aes_gcm_and_rotation() -> None:
    k1 = base64.b64encode(b"a" * 32).decode("ascii")
    k2 = base64.b64encode(b"b" * 32).decode("ascii")
    vault_v1 = KeyVault(f"v1:{k1}", active_key_id="v1")
    enc = vault_v1.encrypt("sk-test-1234567890")
    assert enc.key_id == "v1"
    assert "sk-test" not in enc.ciphertext_b64

    # Rotacion: v2 activa, v1 sigue disponible para descifrar registros antiguos
    vault_v2 = KeyVault(f"v1:{k1},v2:{k2}", active_key_id="v2")
    assert vault_v2.decrypt(enc) == "sk-test-1234567890"
    enc_v2 = vault_v2.encrypt("sk-new-abcdef")
    assert enc_v2.key_id == "v2"
    assert vault_v2.decrypt(enc_v2) == "sk-new-abcdef"


def test_mask_secret() -> None:
    assert mask_secret("sk-1234567890abcd") == "sk-...abcd"
    assert mask_secret("1234") == "****"


@pytest.mark.parametrize(
    "blocked_url",
    [
        "http://127.0.0.1:8000/v1/models",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5/internal",
        "http://192.168.1.10/api",
        "file:///etc/passwd",
    ],
)
def test_ssrf_blocks_forbidden_urls(blocked_url: str) -> None:
    with pytest.raises(ValueError):
        validate_outbound_url(blocked_url, resolve_dns=False)


def test_ssrf_allows_whitelisted_internal_host() -> None:
    url = "http://ollama:11434/api/chat"
    assert (
        validate_outbound_url(
            url,
            allowed_internal_hosts=frozenset({"ollama"}),
            resolve_dns=False,
        )
        == url
    )
