"""Worker asincrono ARQ conectado a Valkey 8."""

from __future__ import annotations

from typing import Any

from arq.connections import RedisSettings

from app.core.config import get_settings


async def ping_task(_ctx: dict[str, Any]) -> str:
    return "pong"


class WorkerSettings:
    functions = [ping_task]
    redis_settings = RedisSettings.from_dsn(get_settings().valkey_url)
    max_jobs = 10
    job_timeout = 300
