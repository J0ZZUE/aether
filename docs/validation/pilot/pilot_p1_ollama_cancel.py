"""Piloto P1 (Compuerta 3.5): Ollama en Docker + SSE + cancelacion cooperativa via Valkey Pub/Sub."""

from __future__ import annotations

import asyncio
import json
import os
import time
import uuid

import httpx
import redis.asyncio as aioredis

OLLAMA_URL = os.getenv("PILOT_OLLAMA_URL", "http://127.0.0.1:11434")
VALKEY_URL = os.getenv("PILOT_VALKEY_URL", "redis://127.0.0.1:6379/0")
CHAT_MODEL = os.getenv("PILOT_CHAT_MODEL", "qwen2.5:0.5b")
EMBED_MODEL = os.getenv("PILOT_EMBED_MODEL", "nomic-embed-text")
CANCEL_THRESHOLD_MS = 500.0


async def check_services(client: httpx.AsyncClient, rds: aioredis.Redis) -> None:
    pong = await rds.ping()
    assert pong is True, "Valkey no respondio PING"
    resp = await client.get(f"{OLLAMA_URL}/api/tags", timeout=10.0)
    resp.raise_for_status()
    models = [m["name"] for m in resp.json().get("models", [])]
    print(f"[INFO] Valkey PING: OK | Modelos Ollama disponibles: {models}")


async def test_embeddings(client: httpx.AsyncClient) -> bool:
    t0 = time.perf_counter()
    resp = await client.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": EMBED_MODEL, "input": "Aether RAG hybrid search validation"},
        timeout=60.0,
    )
    resp.raise_for_status()
    vectors = resp.json().get("embeddings", [])
    elapsed_ms = (time.perf_counter() - t0) * 1000
    dim = len(vectors[0]) if vectors else 0
    ok = dim == 768
    status = "PASO" if ok else "FALLO"
    print(f"[{status}] Embeddings ({EMBED_MODEL}): dim={dim}, latency={elapsed_ms:.1f} ms")
    return ok


async def test_streaming_and_cancel(client: httpx.AsyncClient, rds: aioredis.Redis) -> bool:
    run_id = str(uuid.uuid4())
    channel = f"cancel:{run_id}"
    cancel_event = asyncio.Event()
    pubsub = rds.pubsub()
    await pubsub.subscribe(channel)

    async def listen_cancel() -> None:
        async for msg in pubsub.listen():
            if msg.get("type") == "message":
                cancel_event.set()
                break

    listener_task = asyncio.create_task(listen_cancel())
    ttft_ms: float | None = None
    cancel_sent_at: float | None = None
    cancel_latency_ms: float | None = None
    tokens_received = 0
    cancelled = False

    start = time.perf_counter()
    payload = {
        "model": CHAT_MODEL,
        "messages": [
            {
                "role": "user",
                "content": "Escribe una explicacion detallada de 10 parrafos sobre arquitectura distribuida.",
            }
        ],
        "stream": True,
    }

    try:
        async with client.stream("POST", f"{OLLAMA_URL}/api/chat", json=payload, timeout=120.0) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if cancel_event.is_set():
                    cancel_latency_ms = (time.perf_counter() - (cancel_sent_at or start)) * 1000
                    cancelled = True
                    break
                if not line:
                    continue
                chunk = json.loads(line)
                content = chunk.get("message", {}).get("content", "")
                if content:
                    if ttft_ms is None:
                        ttft_ms = (time.perf_counter() - start) * 1000
                    tokens_received += 1
                    if tokens_received == 5 and cancel_sent_at is None:
                        cancel_sent_at = time.perf_counter()
                        await rds.publish(channel, "stop")
                if chunk.get("done"):
                    break
    finally:
        listener_task.cancel()
        await pubsub.unsubscribe(channel)
        await pubsub.aclose()

    ok = cancelled and cancel_latency_ms is not None and cancel_latency_ms < CANCEL_THRESHOLD_MS
    status = "PASO" if ok else "FALLO"
    print(
        f"[{status}] Streaming + Cancel ({CHAT_MODEL}): "
        f"ttft={ttft_ms or -1:.1f} ms, tokens={tokens_received}, "
        f"cancelled={cancelled}, cancel_latency={cancel_latency_ms or -1:.1f} ms"
    )
    return ok


async def main() -> int:
    rds = aioredis.from_url(VALKEY_URL, decode_responses=True)
    async with httpx.AsyncClient() as client:
        try:
            await check_services(client, rds)
            emb_ok = await test_embeddings(client)
            cancel_ok = await test_streaming_and_cancel(client, rds)
            return 0 if (emb_ok and cancel_ok) else 1
        finally:
            await rds.aclose()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
