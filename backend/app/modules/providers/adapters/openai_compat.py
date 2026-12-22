"""Adaptador OpenAI-compatible (OpenAI, Groq, OpenRouter, vLLM, etc.)."""

from __future__ import annotations

import asyncio
import json
import time
from collections.abc import AsyncIterator
from typing import Any

import httpx

from app.modules.providers.adapters.base import AdapterEvent, BaseModelAdapter, ProviderHealth


class OpenAICompatibleAdapter(BaseModelAdapter):
    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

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
            "temperature": temperature,
        }
        async with (
            httpx.AsyncClient(timeout=self.timeout) as client,
            client.stream(
                "POST",
                f"{self.base_url}/v1/chat/completions",
                headers=self._headers(),
                json=payload,
            ) as resp,
        ):
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if cancel_event is not None and cancel_event.is_set():
                    yield AdapterEvent(kind="cancelled", data={"reason": "user_requested"})
                    return
                if not line or not line.startswith("data: "):
                    continue
                body = line[6:].strip()
                if body == "[DONE]":
                    yield AdapterEvent(kind="done", data={})
                    return
                data = json.loads(body)
                choices = data.get("choices", [])
                if choices:
                    delta = choices[0].get("delta", {}).get("content")
                    if delta:
                        yield AdapterEvent(kind="token", data={"delta": delta})

    async def embed(self, *, model: str, texts: list[str]) -> list[list[float]]:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.post(
                f"{self.base_url}/v1/embeddings",
                headers=self._headers(),
                json={"model": model, "input": texts},
            )
            resp.raise_for_status()
            items = resp.json().get("data", [])
            return [list(item["embedding"]) for item in items]

    async def health_check(self) -> ProviderHealth:
        t0 = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.base_url}/v1/models", headers=self._headers())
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
            resp = await client.get(f"{self.base_url}/v1/models", headers=self._headers())
            resp.raise_for_status()
            return [str(m["id"]) for m in resp.json().get("data", [])]
