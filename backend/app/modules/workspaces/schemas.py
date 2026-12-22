"""Esquemas Pydantic para Espacios, Miembros, Carpetas y Colecciones."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.workspace import WorkspaceRole


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=1000)


class WorkspacePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    created_by: uuid.UUID
    created_at: datetime


class MemberAddRequest(BaseModel):
    email: EmailStr
    role: WorkspaceRole


class MemberPublic(BaseModel):
    id: uuid.UUID
    workspace_id: uuid.UUID
    user_id: uuid.UUID
    email: EmailStr
    full_name: str
    role: str


class FolderCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    parent_id: uuid.UUID | None = None


class FolderPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID
    parent_id: uuid.UUID | None
    name: str
    created_by: uuid.UUID
    created_at: datetime


class CollectionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=1000)
    folder_id: uuid.UUID | None = None
    embedding_model: str = Field(default="nomic-embed-text", min_length=1, max_length=120)
    embedding_dim: int = Field(default=768, ge=64, le=4096)


class CollectionPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID
    folder_id: uuid.UUID | None
    name: str
    description: str | None
    embedding_model: str
    embedding_dim: int
    created_by: uuid.UUID
    created_at: datetime
