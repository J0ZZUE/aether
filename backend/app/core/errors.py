"""Manejo estandarizado de errores bajo RFC 9457 (Problem Details)."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

PROBLEM_MEDIA_TYPE = "application/problem+json"


class ProblemDetail(BaseModel):
    type: str
    title: str
    status: int
    detail: str
    instance: str
    request_id: str | None = None


class AetherError(Exception):
    """Excepcion de dominio mapeada a RFC 9457."""

    def __init__(
        self,
        *,
        status: int,
        title: str,
        detail: str,
        error_type: str = "about:blank",
    ) -> None:
        super().__init__(detail)
        self.status = status
        self.title = title
        self.detail = detail
        self.error_type = error_type


def _request_id(request: Request) -> str | None:
    value = getattr(request.state, "request_id", None)
    return str(value) if value is not None else None


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AetherError)
    async def handle_aether_error(request: Request, exc: AetherError) -> JSONResponse:
        problem = ProblemDetail(
            type=exc.error_type,
            title=exc.title,
            status=exc.status,
            detail=exc.detail,
            instance=str(request.url.path),
            request_id=_request_id(request),
        )
        return JSONResponse(
            status_code=exc.status,
            content=problem.model_dump(),
            media_type=PROBLEM_MEDIA_TYPE,
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        problem = ProblemDetail(
            type="https://aether.local/errors/http",
            title=str(exc.detail) if isinstance(exc.detail, str) else "Error HTTP",
            status=exc.status_code,
            detail=str(exc.detail),
            instance=str(request.url.path),
            request_id=_request_id(request),
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=problem.model_dump(),
            media_type=PROBLEM_MEDIA_TYPE,
        )
