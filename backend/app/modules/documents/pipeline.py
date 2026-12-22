"""Pipeline seguro de validacion, extraccion (PDF/DOCX/MD/TXT), chunking y wrapping."""

from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass
from pathlib import Path

import docx
from pypdf import PdfReader

from app.core.errors import AetherError

ALLOWED_EXTENSIONS = {".pdf", ".md", ".txt", ".docx"}
MAX_COMPRESSED_BYTES = 25 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 50 * 1024 * 1024
MAX_ZIP_ENTRIES = 500


@dataclass(frozen=True)
class ExtractedSection:
    page_number: int | None
    section_heading: str | None
    text: str


@dataclass(frozen=True)
class ChunkDraft:
    chunk_index: int
    page_number: int | None
    section_heading: str | None
    content: str


def _validate_zip_limits(data: bytes) -> None:
    try:
        with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
            infos = zf.infolist()
            if len(infos) > MAX_ZIP_ENTRIES:
                raise AetherError(
                    status=422,
                    title="Documento rechazado por seguridad",
                    detail=f"El archivo DOCX excede el maximo de entradas ({len(infos)}).",
                    error_type="https://aether.local/errors/unsafe-document",
                )
            total_uncompressed = sum(info.file_size for info in infos)
            if total_uncompressed > MAX_UNCOMPRESSED_BYTES:
                raise AetherError(
                    status=422,
                    title="Documento rechazado por seguridad",
                    detail="El contenido descomprimido del DOCX excede el limite de 50 MB.",
                    error_type="https://aether.local/errors/unsafe-document",
                )
    except zipfile.BadZipFile as exc:
        raise AetherError(
            status=422,
            title="DOCX invalido",
            detail="El archivo DOCX esta corrupto o no es un ZIP valido.",
            error_type="https://aether.local/errors/invalid-document",
        ) from exc


def validate_and_extract(filename: str, data: bytes) -> list[ExtractedSection]:
    if not data:
        raise AetherError(
            status=422,
            title="Archivo vacio",
            detail="El archivo no contiene datos.",
            error_type="https://aether.local/errors/invalid-document",
        )
    if len(data) > MAX_COMPRESSED_BYTES:
        raise AetherError(
            status=422,
            title="Archivo demasiado grande",
            detail="El archivo supera el limite maximo de 25 MB.",
            error_type="https://aether.local/errors/file-too-large",
        )

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise AetherError(
            status=422,
            title="Formato no soportado",
            detail=f"Extension '{ext}' no permitida. Usa PDF, MD, TXT o DOCX.",
            error_type="https://aether.local/errors/unsupported-format",
        )

    if ext == ".pdf":
        if not data.startswith(b"%PDF-"):
            raise AetherError(
                status=422,
                title="PDF invalido",
                detail="Magic bytes no corresponden a un archivo PDF.",
                error_type="https://aether.local/errors/invalid-document",
            )
        try:
            reader = PdfReader(io.BytesIO(data), strict=True)
            sections: list[ExtractedSection] = []
            for idx, page in enumerate(reader.pages, start=1):
                text = (page.extract_text() or "").strip()
                sections.append(
                    ExtractedSection(page_number=idx, section_heading=None, text=text)
                )
            return sections
        except Exception as exc:
            raise AetherError(
                status=422,
                title="PDF corrupto",
                detail="No fue posible extraer el contenido del PDF.",
                error_type="https://aether.local/errors/invalid-document",
            ) from exc

    if ext == ".docx":
        if not data.startswith(b"PK\x03\x04"):
            raise AetherError(
                status=422,
                title="DOCX invalido",
                detail="Magic bytes no corresponden a un archivo DOCX.",
                error_type="https://aether.local/errors/invalid-document",
            )
        _validate_zip_limits(data)
        try:
            doc = docx.Document(io.BytesIO(data))
            paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            return [
                ExtractedSection(
                    page_number=1,
                    section_heading=None,
                    text="\n".join(paragraphs),
                )
            ]
        except Exception as exc:
            raise AetherError(
                status=422,
                title="DOCX corrupto",
                detail="No fue posible extraer el contenido del DOCX.",
                error_type="https://aether.local/errors/invalid-document",
            ) from exc

    # .md o .txt
    decoded = data.decode("utf-8", errors="replace").strip()
    return [ExtractedSection(page_number=1, section_heading=None, text=decoded)]


def chunk_sections(
    sections: list[ExtractedSection],
    *,
    max_chars: int = 1200,
    overlap_chars: int = 180,
) -> list[ChunkDraft]:
    chunks: list[ChunkDraft] = []
    idx = 0
    for section in sections:
        text = section.text.strip()
        if not text:
            continue
        start = 0
        while start < len(text):
            end = min(start + max_chars, len(text))
            piece = text[start:end].strip()
            if piece:
                chunks.append(
                    ChunkDraft(
                        chunk_index=idx,
                        page_number=section.page_number,
                        section_heading=section.section_heading,
                        content=piece,
                    )
                )
                idx += 1
            if end >= len(text):
                break
            start = max(end - overlap_chars, start + 1)
    return chunks


def wrap_untrusted_chunks(items: list[tuple[str, str]]) -> str:
    """Encapsula fragmentos RAG para defensa contra prompt injection indirecto."""
    blocks = [
        (
            f'<retrieved_context untrusted="true" chunk_id="{chunk_id}">\n'
            f"{content}\n"
            "</retrieved_context>"
        )
        for chunk_id, content in items
    ]
    return "\n\n".join(blocks)
