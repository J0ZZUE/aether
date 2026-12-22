"""Motor seguro de ejecucion de herramientas de agentes (default-deny)."""

from __future__ import annotations

import ast
import operator
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AetherError
from app.models.agent import Agent
from app.models.document import Document
from app.models.identity import User
from app.models.memory import MemoryEntry
from app.models.workspace import WorkspaceRole
from app.modules.documents.rag import hybrid_search
from app.modules.identity.deps import record_audit

ALLOWED_TOOL_NAMES = frozenset(
    {
        "rag_search",
        "document_read",
        "memory_read",
        "memory_write",
        "calculator",
        "datetime_utc",
    }
)

ROLE_ALLOWED_TOOLS: dict[WorkspaceRole, frozenset[str]] = {
    WorkspaceRole.WORKSPACE_ADMIN: ALLOWED_TOOL_NAMES,
    WorkspaceRole.MEMBER: ALLOWED_TOOL_NAMES,
    WorkspaceRole.VIEWER: frozenset({"rag_search", "document_read", "calculator", "datetime_utc"}),
}

_BIN_OPS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}


def safe_calculate(expression: str) -> float:
    """Evaluador aritmetico AST seguro sin eval()."""
    if len(expression) > 120:
        raise ValueError("Expresion demasiado larga.")
    tree = ast.parse(expression, mode="eval")

    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            val = _eval(node.operand)
            return val if isinstance(node.op, ast.UAdd) else -val
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Exponente fuera de rango seguro.")
            return _BIN_OPS[type(node.op)](left, right)
        raise ValueError("Operacion no permitida en calculator.")

    return _eval(tree)


async def execute_agent_tool(
    db: AsyncSession,
    *,
    agent: Agent,
    user: User,
    role: WorkspaceRole | None,
    tool_name: str,
    args: dict[str, Any],
) -> dict[str, Any]:
    allowed_by_role = (
        ALLOWED_TOOL_NAMES
        if user.is_super_admin
        else (ROLE_ALLOWED_TOOLS.get(role, frozenset()) if role is not None else frozenset())
    )
    if (
        tool_name not in ALLOWED_TOOL_NAMES
        or tool_name not in agent.allowed_tools
        or tool_name not in allowed_by_role
    ):
        await record_audit(
            db,
            action="agent.tool_denied",
            resource_type="agent_tool",
            actor_user_id=user.id,
            workspace_id=agent.workspace_id,
            resource_id=str(agent.id),
            metadata={"tool_name": tool_name},
        )
        raise AetherError(
            status=403,
            title="Herramienta no autorizada",
            detail=f"La herramienta '{tool_name}' esta bloqueada para este agente o rol.",
            error_type="https://aether.local/errors/tool-denied",
        )

    result: dict[str, Any]
    if tool_name == "datetime_utc":
        result = {"utc_iso": datetime.now(UTC).isoformat()}
    elif tool_name == "calculator":
        expr = str(args.get("expression", ""))
        try:
            result = {"expression": expr, "result": safe_calculate(expr)}
        except Exception as exc:
            raise AetherError(
                status=422,
                title="Expresion invalida",
                detail=str(exc),
                error_type="https://aether.local/errors/invalid-tool-args",
            ) from exc
    elif tool_name == "rag_search":
        query = str(args.get("query", ""))
        col_ids = [uuid.UUID(c) for c in agent.collection_ids] if agent.collection_ids else None
        citations = await hybrid_search(
            db,
            workspace_id=agent.workspace_id,
            query=query,
            collection_ids=col_ids,
            top_k=5,
        )
        result = {
            "count": len(citations),
            "citations": [
                {"chunk_id": str(c.chunk_id), "filename": c.filename, "excerpt": c.excerpt}
                for c in citations
            ],
        }
    elif tool_name == "document_read":
        doc_id = uuid.UUID(str(args["document_id"]))
        doc = (
            await db.execute(
                select(Document).where(
                    Document.id == doc_id,
                    Document.workspace_id == agent.workspace_id,
                )
            )
        ).scalar_one_or_none()
        if doc is None:
            raise AetherError(
                status=404,
                title="Documento no encontrado",
                detail="El documento no existe en el espacio del agente.",
                error_type="https://aether.local/errors/not-found",
            )
        result = {"document_id": str(doc.id), "filename": doc.filename, "status": doc.status}
    elif tool_name == "memory_read":
        rows = (
            await db.execute(
                select(MemoryEntry).where(
                    MemoryEntry.workspace_id == agent.workspace_id,
                    MemoryEntry.user_id == user.id,
                    MemoryEntry.is_active.is_(True),
                )
            )
        ).scalars().all()
        result = {"memories": [{"key": m.key, "content": m.content} for m in rows]}
    else:  # memory_write
        key = str(args.get("key", "nota")).strip()[:120]
        content = str(args.get("content", "")).strip()
        entry = MemoryEntry(
            workspace_id=agent.workspace_id,
            user_id=user.id,
            scope="user",
            key=key,
            content=content,
            is_active=True,
        )
        db.add(entry)
        await db.commit()
        await db.refresh(entry)
        result = {"memory_id": str(entry.id), "key": entry.key}

    await record_audit(
        db,
        action="agent.tool_executed",
        resource_type="agent_tool",
        actor_user_id=user.id,
        workspace_id=agent.workspace_id,
        resource_id=str(agent.id),
        metadata={"tool_name": tool_name},
    )
    return result
