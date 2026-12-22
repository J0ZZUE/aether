"""Esquemas Pydantic para Conversaciones, Streaming SSE y Run Traces."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversationCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    agent_id: uuid.UUID | None = None
    model_config_id: uuid.UUID | None = None


class ConversationUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class ConversationPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID
    user_id: uuid.UUID
    agent_id: uuid.UUID | None
    model_config_id: uuid.UUID | None
    title: str
    created_at: datetime


class MessagePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    conversation_id: uuid.UUID
    role: str
    content: str
    created_at: datetime


class RunStreamRequest(BaseModel):
    conversation_id: uuid.UUID
    prompt: str = Field(min_length=1, max_length=12_000)
    use_rag: bool = True
    collection_ids: list[uuid.UUID] | None = None
    top_k: int = Field(default=3, ge=1, le=10)
    model_name: str = "qwen2.5:0.5b"
    provider_kind: str = "local"
    provider_id: uuid.UUID | None = None
    agent_id: uuid.UUID | None = None


class RunTraceCitation(BaseModel):
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    page_number: int | None
    excerpt: str
    score: float


class RunTracePublic(BaseModel):
    id: uuid.UUID
    model_name: str
    provider_kind: str
    status: str
    tokens_in: int
    tokens_out: int
    cost_usd: float
    latency_ms: float
    created_at: datetime
    citations: list[RunTraceCitation]
