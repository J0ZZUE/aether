"""Metricas Prometheus reales para observabilidad Tier 1."""

from __future__ import annotations

from fastapi import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

HTTP_REQUESTS = Counter(
    "aether_http_requests_total",
    "Total HTTP requests handled by Aether API",
    ["method", "status"],
)

RUNS_TOTAL = Counter(
    "aether_runs_total",
    "Total AI runs executed",
    ["provider_kind", "status"],
)

RUN_TOKENS = Counter(
    "aether_run_tokens_total",
    "Total AI tokens processed",
    ["direction"],
)


def metrics_response() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
