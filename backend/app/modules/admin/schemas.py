"""Esquemas Pydantic para Administracion."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class QuotaUpdate(BaseModel):
    max_tokens_daily: int = Field(ge=1, le=100_000_000)
    max_tokens_monthly: int = Field(ge=1, le=1_000_000_000)
    max_cost_usd_monthly: float = Field(ge=0.0, le=100_000.0)
    fallback_to_local: bool = True


class QuotaPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    workspace_id: uuid.UUID
    max_tokens_daily: int
    max_tokens_monthly: int
    max_cost_usd_monthly: float
    fallback_to_local: bool


class UsageSummary(BaseModel):
    workspace_id: uuid.UUID
    total_runs: int
    tokens_in: int
    tokens_out: int
    total_cost_usd: float


class AuditLogPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID | None
    actor_user_id: uuid.UUID | None
    action: str
    resource_type: str
    resource_id: str | None
    metadata_json: dict[str, Any]
    created_at: datetime
