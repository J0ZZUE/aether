"""Adaptador para Ollama local (NDJSON streaming + embeddings)."""

from __future__ import annotations

import asyncio
import json
import time
from collections.abc import AsyncIterator
from typing import Any

import httpx

from app.modules.providers.adapters.base import AdapterEvent, BaseModelAdapter, ProviderHealth


class OllamaAdapter(BaseModelAdapter):
    async def stream_chat(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        cancel_event: asyncio.Event | None = None,
        temperature: float = 0.2,
    ) -> AsyncIterator[AdapterEvent]:
        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "options": {"temperature": temperature},
        }
        async with (
            httpx.AsyncClient(timeout=self.timeout) as client,
            client.stream("POST", f"{self.base_url}/api/chat", json=payload) as resp,
        ):
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if cancel_event is not None and cancel_event.is_set():
                    yield AdapterEvent(kind="cancelled", data={"reason": "user_requested"})
                    return
                if not line:
                    continue
                chunk = json.loads(line)
                delta = chunk.get("message", {}).get("content", "")
                if delta:
                    yield AdapterEvent(kind="token", data={"delta": delta})
                if chunk.get("done"):
                    yield AdapterEvent(kind="done", data={})
                    return

    async def embed(self, *, model: str, texts: list[str]) -> list[list[float]]:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.post(
                f"{self.base_url}/api/embed",
                json={"model": model, "input": texts},
            )
            resp.raise_for_status()
            data = resp.json()
            vectors: list[list[float]] = data.get("embeddings", [])
            return vectors

    async def health_check(self) -> ProviderHealth:
        t0 = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
                resp.raise_for_status()
            return ProviderHealth(ok=True, latency_ms=(time.perf_counter() - t0) * 1000)
        except Exception as exc:
            return ProviderHealth(
                ok=False,
                latency_ms=(time.perf_counter() - t0) * 1000,
                detail=str(exc),
            )

    async def list_models(self) -> list[str]:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{self.base_url}/api/tags")
            resp.raise_for_status()
            return [str(m["name"]) for m in resp.json().get("models", [])]
