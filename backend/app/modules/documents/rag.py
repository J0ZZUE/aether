"""RAG hibrido (vectorial + lexico) con Reciprocal Rank Fusion (RRF, k=60)."""

from __future__ import annotations

import hashlib
import math
import re
import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document, DocumentChunk

_TOKEN_RE = re.compile(r"[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ]+")


def compute_local_embedding(text: str, dim: int = 64) -> list[float]:
    """Embedding determinista ligero para fallback/pruebas sin proveedor externo."""
    vec = [0.0] * dim
    tokens = [t.lower() for t in _TOKEN_RE.findall(text)]
    if not tokens:
        return vec
    for tok in tokens:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        bucket = digest[0] % dim
        sign = 1.0 if (digest[1] % 2 == 0) else -1.0
        vec[bucket] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


def _lexical_score(query_tokens: set[str], content: str) -> float:
    if not query_tokens:
        return 0.0
    content_tokens = {t.lower() for t in _TOKEN_RE.findall(content)}
    if not content_tokens:
        return 0.0
    return float(len(query_tokens & content_tokens)) / float(len(query_tokens))


@dataclass(frozen=True)
class RetrievedCitation:
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    filename: str
    page_number: int | None
    section_heading: str | None
    excerpt: str
    score: float


async def hybrid_search(
    db: AsyncSession,
    *,
    workspace_id: uuid.UUID,
    query: str,
    collection_ids: list[uuid.UUID] | None = None,
    query_embedding: list[float] | None = None,
    top_k: int = 5,
    rrf_k: int = 60,
) -> list[RetrievedCitation]:
    stmt = (
        select(DocumentChunk, Document)
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(
            DocumentChunk.workspace_id == workspace_id,
            Document.workspace_id == workspace_id,
            DocumentChunk.version == Document.active_version,
        )
    )
    if collection_ids:
        stmt = stmt.where(DocumentChunk.collection_id.in_(collection_ids))

    rows = (await db.execute(stmt)).all()
    if not rows:
        return []

    q_vec = query_embedding or compute_local_embedding(query)
    q_tokens = {t.lower() for t in _TOKEN_RE.findall(query)}

    vec_scored: list[tuple[uuid.UUID, float]] = []
    lex_scored: list[tuple[uuid.UUID, float]] = []
    row_map: dict[uuid.UUID, tuple[DocumentChunk, Document]] = {}

    for chunk, doc in rows:
        row_map[chunk.id] = (chunk, doc)
        c_vec = chunk.embedding_json or compute_local_embedding(chunk.content, dim=len(q_vec))
        vec_scored.append((chunk.id, cosine_similarity(q_vec, c_vec)))
        lex_scored.append((chunk.id, _lexical_score(q_tokens, chunk.content)))

    vec_scored.sort(key=lambda item: item[1], reverse=True)
    lex_scored.sort(key=lambda item: item[1], reverse=True)

    scores: dict[uuid.UUID, float] = {}
    for rank, (cid, _val) in enumerate(vec_scored, start=1):
        scores[cid] = scores.get(cid, 0.0) + (1.0 / (rrf_k + rank))
    for rank, (cid, val) in enumerate(lex_scored, start=1):
        if val > 0.0:
            scores[cid] = scores.get(cid, 0.0) + (1.0 / (rrf_k + rank))

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top_k]
    citations: list[RetrievedCitation] = []
    for cid, score in ranked:
        chunk, doc = row_map[cid]
        excerpt = chunk.content[:320] + ("…" if len(chunk.content) > 320 else "")
        citations.append(
            RetrievedCitation(
                chunk_id=chunk.id,
                document_id=doc.id,
                filename=doc.filename,
                page_number=chunk.page_number,
                section_heading=chunk.section_heading,
                excerpt=excerpt,
                score=round(score, 6),
            )
        )
    return citations
