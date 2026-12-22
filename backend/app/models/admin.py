"""Modelo de Cuotas FinOps por espacio de trabajo."""

from __future__ import annotations

import uuid

from sqlalchemy import Boolean, Float, ForeignKey, Integer, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class WorkspaceQuota(TimestampMixin, Base):
    __tablename__ = "workspace_quotas"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    max_tokens_daily: Mapped[int] = mapped_column(Integer, default=100_000, nullable=False)
    max_tokens_monthly: Mapped[int] = mapped_column(Integer, default=2_000_000, nullable=False)
    max_cost_usd_monthly: Mapped[float] = mapped_column(Float, default=25.0, nullable=False)
    fallback_to_local: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
