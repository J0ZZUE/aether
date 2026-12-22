"""Adaptador Google Gemini (streamGenerateContent + embedContent)."""

from __future__ import annotations

import asyncio
import json
import time
from collections.abc import AsyncIterator
from typing import Any

import httpx

from app.modules.providers.adapters.base import AdapterEvent, BaseModelAdapter, ProviderHealth


class GeminiAdapter(BaseModelAdapter):
    async def stream_chat(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        cancel_event: asyncio.Event | None = None,
        temperature: float = 0.2,
    ) -> AsyncIterator[AdapterEvent]:
        contents = [
            {
                "role": "model" if m.get("role") == "assistant" else "user",
                "parts": [{"text": str(m.get("content", ""))}],
            }
            for m in messages
            if m.get("role") != "system"
        ]
        url = (
            f"{self.base_url}/v1beta/models/{model}:streamGenerateContent"
            f"?alt=sse&key={self.api_key or ''}"
        )
        payload = {"contents": contents, "generationConfig": {"temperature": temperature}}
        async with (
            httpx.AsyncClient(timeout=self.timeout) as client,
            client.stream("POST", url, json=payload) as resp,
        ):
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if cancel_event is not None and cancel_event.is_set():
                    yield AdapterEvent(kind="cancelled", data={"reason": "user_requested"})
                    return
                if not line.startswith("data: "):
                    continue
                data = json.loads(line[6:])
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    for part in parts:
                        text = part.get("text")
                        if text:
                            yield AdapterEvent(kind="token", data={"delta": text})
            yield AdapterEvent(kind="done", data={})

    async def embed(self, *, model: str, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        url = f"{self.base_url}/v1beta/models/{model}:embedContent?key={self.api_key or ''}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for text in texts:
                resp = await client.post(
                    url,
                    json={"content": {"parts": [{"text": text}]}},
                )
                resp.raise_for_status()
                vectors.append(list(resp.json().get("embedding", {}).get("values", [])))
        return vectors

    async def health_check(self) -> ProviderHealth:
        t0 = time.perf_counter()
        if not self.api_key:
            return ProviderHealth(ok=False, latency_ms=0.0, detail="API key ausente")
        return ProviderHealth(
            ok=True,
            latency_ms=(time.perf_counter() - t0) * 1000,
            detail="configurado",
        )

    async def list_models(self) -> list[str]:
        return ["gemini-2.0-flash", "text-embedding-004"]
