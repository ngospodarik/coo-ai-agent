from enum import StrEnum

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base
from core.models.common import utcnow


class AuditEventType(StrEnum):
    USER_REQUEST = "user_request"
    AGENT_DECISION = "agent_decision"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    APPROVAL_REQUESTED = "approval_requested"
    APPROVAL_RESOLVED = "approval_resolved"
    POLICY_BLOCK = "policy_block"
    MEMORY_WRITE = "memory_write"
    MEMORY_DELETE = "memory_delete"
    FOLLOW_UP_WRITE = "follow_up_write"
    FOLLOW_UP_UPDATE = "follow_up_update"


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    actor_id: Mapped[str] = mapped_column(String(255), index=True)
    workspace: Mapped[str] = mapped_column(String(50), index=True)
    event_type: Mapped[AuditEventType] = mapped_column(
        SqlEnum(AuditEventType, native_enum=False),
        index=True,
    )
    run_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    summary: Mapped[str] = mapped_column(String(255))
    details_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
