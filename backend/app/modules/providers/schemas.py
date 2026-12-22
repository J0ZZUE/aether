"""Esquemas Pydantic para Proveedores y Modelos."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.provider import ProviderKind


class ProviderCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    kind: ProviderKind
    base_url: str = Field(min_length=8, max_length=512)
    api_key: str | None = Field(default=None, max_length=512)
    is_default_fallback: bool = False


class ProviderPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID | None
    name: str
    kind: str
    base_url: str
    api_key_masked: str | None
    is_enabled: bool
    is_default_fallback: bool
    created_at: datetime


class ModelConfigCreate(BaseModel):
    model_name: str = Field(min_length=1, max_length=160)
    display_name: str = Field(min_length=1, max_length=160)
    capabilities: dict[str, Any] = Field(default_factory=dict)
    context_window: int = Field(default=8192, ge=256, le=2_000_000)
    input_cost_per_1m: float = Field(default=0.0, ge=0.0)
    output_cost_per_1m: float = Field(default=0.0, ge=0.0)


class ModelConfigPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    provider_id: uuid.UUID
    model_name: str
    display_name: str
    capabilities: dict[str, Any]
    context_window: int
    input_cost_per_1m: float
    output_cost_per_1m: float
    is_enabled: bool
    created_at: datetime
