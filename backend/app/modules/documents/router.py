"""Endpoints de Documentos seguros y consulta RAG hibrida."""

from __future__ import annotations

import hashlib
import uuid

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AetherError
from app.db.session import get_db_session
from app.models.document import Document, DocumentChunk, DocumentStatus
from app.models.identity import User
from app.models.workspace import Collection, Workspace, WorkspaceRole
from app.modules.documents.pipeline import (
    chunk_sections,
    validate_and_extract,
    wrap_untrusted_chunks,
)
from app.modules.documents.rag import compute_local_embedding, hybrid_search
from app.modules.documents.schemas import (
    CitationPublic,
    DocumentChunkPublic,
    DocumentPublic,
    RagQueryRequest,
    RagQueryResponse,
)
from app.modules.identity.deps import get_current_user, require_csrf
from app.modules.workspaces.deps import require_workspace_access

router = APIRouter(prefix="/workspaces/{workspace_id}", tags=["documents-rag"])
WRITE_ROLES = {WorkspaceRole.WORKSPACE_ADMIN, WorkspaceRole.MEMBER}


@router.get("/documents", response_model=list[DocumentPublic])
async def list_documents(
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[DocumentPublic]:
    rows = (
        await db.execute(
            select(Document)
            .where(Document.workspace_id == workspace.id)
            .order_by(Document.created_at.desc())
        )
    ).scalars().all()
    return [DocumentPublic.model_validate(d) for d in rows]


@router.post(
    "/documents",
    response_model=DocumentPublic,
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def upload_document(
    collection_id: uuid.UUID = Form(...),
    file: UploadFile = File(...),
    workspace: Workspace = Depends(require_workspace_access(WRITE_ROLES)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
) -> DocumentPublic:
    col = (
        await db.execute(
            select(Collection).where(
                Collection.id == collection_id,
                Collection.workspace_id == workspace.id,
            )
        )
    ).scalar_one_or_none()
    if col is None:
        raise AetherError(
            status=404,
            title="Coleccion no encontrada",
            detail="La coleccion indicada no pertenece a este espacio.",
            error_type="https://aether.local/errors/not-found",
        )

    filename = file.filename or "upload.txt"
    data = await file.read()
    sections = validate_and_extract(filename, data)
    drafts = chunk_sections(sections)

    doc = Document(
        workspace_id=workspace.id,
        collection_id=col.id,
        filename=filename,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
        storage_key=f"{workspace.id}/{col.id}/{uuid.uuid4().hex}-{filename}",
        status=DocumentStatus.READY.value,
        active_version=1,
        uploaded_by=current_user.id,
    )
    db.add(doc)
    await db.flush()

    for draft in drafts:
        db.add(
            DocumentChunk(
                workspace_id=workspace.id,
                collection_id=col.id,
                document_id=doc.id,
                version=1,
                chunk_index=draft.chunk_index,
                page_number=draft.page_number,
                section_heading=draft.section_heading,
                content=draft.content,
                embedding_json=compute_local_embedding(draft.content),
            )
        )

    await db.commit()
    await db.refresh(doc)
    return DocumentPublic.model_validate(doc)


@router.get("/documents/{document_id}/chunks", response_model=list[DocumentChunkPublic])
async def list_document_chunks(
    document_id: uuid.UUID,
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> list[DocumentChunkPublic]:
    doc = (
        await db.execute(
            select(Document).where(
                Document.id == document_id,
                Document.workspace_id == workspace.id,
            )
        )
    ).scalar_one_or_none()
    if doc is None:
        raise AetherError(
            status=404,
            title="Documento no encontrado",
            detail="El documento no existe en este espacio.",
            error_type="https://aether.local/errors/not-found",
        )
    rows = (
        await db.execute(
            select(DocumentChunk)
            .where(
                DocumentChunk.document_id == doc.id,
                DocumentChunk.workspace_id == workspace.id,
                DocumentChunk.version == doc.active_version,
            )
            .order_by(DocumentChunk.chunk_index.asc())
        )
    ).scalars().all()
    return [DocumentChunkPublic.model_validate(c) for c in rows]


@router.post(
    "/rag/query",
    response_model=RagQueryResponse,
    dependencies=[Depends(require_csrf)],
)
async def query_rag(
    payload: RagQueryRequest,
    workspace: Workspace = Depends(require_workspace_access()),
    db: AsyncSession = Depends(get_db_session),
) -> RagQueryResponse:
    citations = await hybrid_search(
        db,
        workspace_id=workspace.id,
        query=payload.query,
        collection_ids=payload.collection_ids,
        top_k=payload.top_k,
    )
    wrapped = wrap_untrusted_chunks([(str(c.chunk_id), c.excerpt) for c in citations])
    return RagQueryResponse(
        query=payload.query,
        citations=[
            CitationPublic(
                chunk_id=c.chunk_id,
                document_id=c.document_id,
                filename=c.filename,
                page_number=c.page_number,
                section_heading=c.section_heading,
                excerpt=c.excerpt,
                score=c.score,
            )
            for c in citations
        ],
        untrusted_context=wrapped,
    )
