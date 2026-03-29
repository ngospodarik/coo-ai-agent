from enum import StrEnum

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base
from core.models.common import utcnow


class MemoryKind(StrEnum):
    PROFILE = "profile"
    PROJECT = "project"
    EPISODIC = "episodic"


class MemorySensitivity(StrEnum):
    LOW = "low"
    INTERNAL = "internal"
    SENSITIVE = "sensitive"


class MemoryItem(Base):
    __tablename__ = "memory_items"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(255), index=True)
    workspace: Mapped[str] = mapped_column(String(50), index=True)
    kind: Mapped[MemoryKind] = mapped_column(
        SqlEnum(MemoryKind, native_enum=False),
        index=True,
    )
    source: Mapped[str] = mapped_column(String(100), index=True)
    content: Mapped[str] = mapped_column(Text)
    summary: Mapped[str] = mapped_column(String(255))
    sensitivity: Mapped[MemorySensitivity] = mapped_column(
        SqlEnum(MemorySensitivity, native_enum=False),
        default=MemorySensitivity.INTERNAL,
        index=True,
    )
    embedding_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.5)
    is_pinned: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    access_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
