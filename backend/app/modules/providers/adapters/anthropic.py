"""Adaptador Anthropic (/v1/messages). Sin endpoint nativo de embeddings."""

from __future__ import annotations

import asyncio
import json
import time
from collections.abc import AsyncIterator
from typing import Any

import httpx

from app.core.errors import AetherError
from app.modules.providers.adapters.base import AdapterEvent, BaseModelAdapter, ProviderHealth


class AnthropicAdapter(BaseModelAdapter):
    def _headers(self) -> dict[str, str]:
        return {
            "x-api-key": self.api_key or "",
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

    async def stream_chat(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        cancel_event: asyncio.Event | None = None,
        temperature: float = 0.2,
    ) -> AsyncIterator[AdapterEvent]:
        system_parts = [m["content"] for m in messages if m.get("role") == "system"]
        chat_msgs = [m for m in messages if m.get("role") != "system"]
        payload: dict[str, Any] = {
            "model": model,
            "max_tokens": 2048,
            "messages": chat_msgs,
            "stream": True,
            "temperature": temperature,
        }
        if system_parts:
            payload["system"] = "\n".join(str(p) for p in system_parts)

        async with (
            httpx.AsyncClient(timeout=self.timeout) as client,
            client.stream(
                "POST",
                f"{self.base_url}/v1/messages",
                headers=self._headers(),
                json=payload,
            ) as resp,
        ):
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if cancel_event is not None and cancel_event.is_set():
                    yield AdapterEvent(kind="cancelled", data={"reason": "user_requested"})
                    return
                if not line.startswith("data: "):
                    continue
                data = json.loads(line[6:])
                if data.get("type") == "content_block_delta":
                    text = data.get("delta", {}).get("text")
                    if text:
                        yield AdapterEvent(kind="token", data={"delta": text})
                elif data.get("type") == "message_stop":
                    yield AdapterEvent(kind="done", data={})
                    return

    async def embed(self, *, model: str, texts: list[str]) -> list[list[float]]:
        raise AetherError(
            status=400,
            title="Embeddings no soportados por Anthropic",
            detail="Anthropic no provee endpoint nativo de embeddings. "
            "Configura Ollama, OpenAI-compatible o Google Gemini para RAG.",
            error_type="https://aether.local/errors/embeddings-unsupported",
        )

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
        return ["claude-3-5-sonnet-latest", "claude-3-5-haiku-latest"]
