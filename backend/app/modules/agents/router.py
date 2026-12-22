"""Endpoints de Agentes (/api/v1/workspaces/{workspace_id}/agents)."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AetherError
from app.db.session import get_db_session
from app.models.agent import Agent
from app.models.identity import User
from app.models.workspace import Workspace, WorkspaceMember, WorkspaceRole
from app.modules.agents.schemas import (
    AgentCreate,
    AgentPublic,
    AgentUpdate,
    ToolExecuteRequest,
)
from app.modules.agents.tools import ALLOWED_TOOL_NAMES, execute_agent_tool
from app.modules.identity.deps import get_current_user, require_csrf
from app.modules.workspaces.deps import require_workspace_access

router = APIRouter(prefix="/workspaces/{workspace_id}/agents", tags=["agents"])
WRITE_ROLES = {WorkspaceRole.WORKSPACE_ADMIN, WorkspaceRole.MEMBER}


@router.get("", response_model=list[AgentPublic])
async def list_agents(
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[AgentPublic]:
    rows = (
        await db.execute(
            select(Agent)
            .where(Agent.workspace_id == workspace.id)
            .order_by(Agent.created_at.desc())
        )
    ).scalars().all()
    return [AgentPublic.model_validate(a) for a in rows]


@router.post(
    "",
    response_model=AgentPublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def create_agent(
    payload: AgentCreate,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> AgentPublic:
    unknown = set(payload.allowed_tools) - ALLOWED_TOOL_NAMES
    if unknown:
        raise AetherError(
            status=422,
            title="Herramientas no soportadas",
            detail=f"Herramientas desconocidas: {sorted(unknown)}",
            error_type="https://aether.local/errors/invalid-tool",
        )
    agent = Agent(
        workspace_id=workspace.id,
        name=payload.name.strip(),
        description=payload.description,
        system_prompt=payload.system_prompt,
        prompt_version=1,
        model_config_id=payload.model_config_id,
        allowed_tools=payload.allowed_tools,
        collection_ids=payload.collection_ids,
        memory_enabled=payload.memory_enabled,
        max_iterations=payload.max_iterations,
        created_by=current_user.id,
    )
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    return AgentPublic.model_validate(agent)


@router.patch(
    "/{agent_id}",
    response_model=AgentPublic,
    dependencies=[Depends(require_csrf)],
)
async def update_agent(
    agent_id: uuid.UUID,
    payload: AgentUpdate,
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    db: AsyncSession = Depends(get_db_session),
) -> AgentPublic:
    agent = (
        await db.execute(
            select(Agent).where(Agent.id == agent_id, Agent.workspace_id == workspace.id)
        )
    ).scalar_one_or_none()
    if agent is None:
        raise AetherError(
            status=404,
            title="Agente no encontrado",
            detail="El agente no existe en este espacio.",
            error_type="https://aether.local/errors/not-found",
        )
    if payload.name is not None:
        agent.name = payload.name.strip()
    if payload.system_prompt is not None and payload.system_prompt != agent.system_prompt:
        agent.system_prompt = payload.system_prompt
        agent.prompt_version += 1
    if payload.allowed_tools is not None:
        unknown = set(payload.allowed_tools) - ALLOWED_TOOL_NAMES
        if unknown:
            raise AetherError(
                status=422,
                title="Herramientas no soportadas",
                detail=f"Herramientas desconocidas: {sorted(unknown)}",
                error_type="https://aether.local/errors/invalid-tool",
            )
        agent.allowed_tools = payload.allowed_tools
    if payload.memory_enabled is not None:
        agent.memory_enabled = payload.memory_enabled

    await db.commit()
    await db.refresh(agent)
    return AgentPublic.model_validate(agent)


@router.post(
    "/{agent_id}/tools/execute",
    dependencies=[Depends(require_csrf)],
)
async def run_agent_tool(
    agent_id: uuid.UUID,
    payload: ToolExecuteRequest,
    workspace: Workspace = Depends(require_workspace_access()),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, Any]:
    agent = (
        await db.execute(
            select(Agent).where(Agent.id == agent_id, Agent.workspace_id == workspace.id)
        )
    ).scalar_one_or_none()
    if agent is None:
        raise AetherError(
            status=404,
            title="Agente no encontrado",
            detail="El agente no existe en este espacio.",
            error_type="https://aether.local/errors/not-found",
        )

    mem = (
        await db.execute(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace.id,
                WorkspaceMember.user_id == current_user.id,
            )
        )
    ).scalar_one_or_none()
    role = WorkspaceRole(mem.role) if mem is not None else None
    output = await execute_agent_tool(
        db,
        agent=agent,
        user=current_user,
        role=role,
        tool_name=payload.tool_name,
        args=payload.args,
    )
    return {"tool_name": payload.tool_name, "status": "ok", "result": output}
