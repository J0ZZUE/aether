"""Esquemas Pydantic para Agentes."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AgentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=1000)
    system_prompt: str = Field(min_length=1, max_length=10_000)
    model_config_id: uuid.UUID | None = None
    allowed_tools: list[str] = Field(default_factory=list)
    collection_ids: list[str] = Field(default_factory=list)
    memory_enabled: bool = True
    max_iterations: int = Field(default=5, ge=1, le=10)


class AgentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    system_prompt: str | None = Field(default=None, min_length=1, max_length=10_000)
    allowed_tools: list[str] | None = None
    memory_enabled: bool | None = None


class AgentPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID
    name: str
    description: str | None
    system_prompt: str
    prompt_version: int
    model_config_id: uuid.UUID | None
    allowed_tools: list[str]
    collection_ids: list[str]
    memory_enabled: bool
    max_iterations: int
    created_at: datetime


class ToolExecuteRequest(BaseModel):
    tool_name: str = Field(min_length=1, max_length=64)
    args: dict[str, Any] = Field(default_factory=dict)
