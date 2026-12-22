"""Router principal de API v1."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.health import router as health_router
from app.modules.admin.router import router as admin_router
from app.modules.agents.router import router as agents_router
from app.modules.conversations.router import router as conversations_router
from app.modules.documents.router import router as documents_router
from app.modules.identity.router import router as auth_router
from app.modules.memory.router import router as memory_router
from app.modules.providers.router import router as providers_router
from app.modules.workspaces.router import router as workspaces_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(workspaces_router)
api_v1_router.include_router(providers_router)
api_v1_router.include_router(documents_router)
api_v1_router.include_router(agents_router)
api_v1_router.include_router(memory_router)
api_v1_router.include_router(conversations_router)
api_v1_router.include_router(admin_router)
