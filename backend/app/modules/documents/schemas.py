"""Esquemas Pydantic para Documentos y RAG."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID
    collection_id: uuid.UUID
    filename: str
    content_type: str
    size_bytes: int
    sha256: str
    status: str
    active_version: int
    error_detail: str | None
    created_at: datetime


class DocumentChunkPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    version: int
    chunk_index: int
    page_number: int | None
    section_heading: str | None
    content: str


class RagQueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    collection_ids: list[uuid.UUID] | None = None
    top_k: int = Field(default=5, ge=1, le=20)


class CitationPublic(BaseModel):
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    filename: str
    page_number: int | None
    section_heading: str | None
    excerpt: str
    score: float


class RagQueryResponse(BaseModel):
    query: str
    citations: list[CitationPublic]
    untrusted_context: str
