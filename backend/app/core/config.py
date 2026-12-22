"""Configuracion central tipada via pydantic-settings."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AETHER_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: str = "development"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    database_url: str = "postgresql+asyncpg://aether:aether_dev_pass@localhost:15432/aether"
    valkey_url: str = "redis://localhost:16379/0"
    s3_endpoint: str = "http://localhost:19000"
    s3_bucket: str = "aether-documents"
    s3_access_key: str = "aether_minio_dev"
    s3_secret_key: str = "aether_minio_dev_secret"

    jwt_secret: str = "dev-only-change-me-at-least-32-bytes-long-secret"
    access_token_minutes: int = 15
    refresh_token_days: int = 7

    # Formato: key_id:base64_32bytes[,key_id2:base64_32bytes]
    encryption_keys: str = "v1:ZGV2LW9ubHktMzItYnl0ZXMta2V5LWZvci1hZXRoZXI="
    active_encryption_key_id: str = "v1"
    allowed_internal_hosts: str = "ollama"

    ollama_url: str = "http://localhost:11434"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def allowed_internal_hosts_set(self) -> frozenset[str]:
        return frozenset(
            h.strip().lower() for h in self.allowed_internal_hosts.split(",") if h.strip()
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
