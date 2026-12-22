"""Contrato BaseModelAdapter y CircuitBreaker para proveedores LLM."""

from __future__ import annotations

import asyncio
import time
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class AdapterEvent:
    kind: str  # "token" | "tool_call" | "usage" | "done" | "cancelled" | "error"
    data: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ProviderHealth:
    ok: bool
    latency_ms: float
    detail: str = "ok"


class CircuitBreaker:
    """Circuit breaker simple (closed -> open -> half_open)."""

    def __init__(self, *, failure_threshold: int = 5, recovery_seconds: float = 30.0) -> None:
        self.failure_threshold = failure_threshold
        self.recovery_seconds = recovery_seconds
        self._failures = 0
        self._opened_at: float | None = None

    @property
    def state(self) -> str:
        if self._opened_at is None:
            return "closed"
        if (time.monotonic() - self._opened_at) >= self.recovery_seconds:
            return "half_open"
        return "open"

    def allow_request(self) -> bool:
        return self.state != "open"

    def record_success(self) -> None:
        self._failures = 0
        self._opened_at = None

    def record_failure(self) -> None:
        self._failures += 1
        if self._failures >= self.failure_threshold:
            self._opened_at = time.monotonic()


class BaseModelAdapter(ABC):
    def __init__(self, *, base_url: str, api_key: str | None = None, timeout: float = 60.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    @abstractmethod
    def stream_chat(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        cancel_event: asyncio.Event | None = None,
        temperature: float = 0.2,
    ) -> AsyncIterator[AdapterEvent]:
        ...

    @abstractmethod
    async def embed(self, *, model: str, texts: list[str]) -> list[list[float]]:
        ...

    @abstractmethod
    async def health_check(self) -> ProviderHealth:
        ...

    @abstractmethod
    async def list_models(self) -> list[str]:
        ...
