from enum import StrEnum

from sqlalchemy import DateTime, String, Text
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base
from core.models.common import utcnow


class FollowUpStatus(StrEnum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    SNOOZED = "snoozed"


class FollowUpPriority(StrEnum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"


class FollowUpSource(StrEnum):
    DAILY_BRIEF = "daily_brief"
    MEETING_PREP = "meeting_prep"
    MANUAL = "manual"


class FollowUp(Base):
    __tablename__ = "follow_ups"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(255), index=True)
    workspace: Mapped[str] = mapped_column(String(50), index=True)
    title: Mapped[str] = mapped_column(String(255))
    details: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[FollowUpStatus] = mapped_column(
        SqlEnum(FollowUpStatus, native_enum=False),
        default=FollowUpStatus.NEW,
        index=True,
    )
    priority: Mapped[FollowUpPriority] = mapped_column(
        SqlEnum(FollowUpPriority, native_enum=False),
        default=FollowUpPriority.NORMAL,
        index=True,
    )
    source: Mapped[FollowUpSource] = mapped_column(
        SqlEnum(FollowUpSource, native_enum=False),
        default=FollowUpSource.MANUAL,
        index=True,
    )
    source_run_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    source_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    completed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
