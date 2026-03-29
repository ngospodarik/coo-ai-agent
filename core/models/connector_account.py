from enum import StrEnum

from sqlalchemy import Boolean, DateTime, String, Text
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base
from core.models.common import utcnow


class ConnectorProvider(StrEnum):
    GOOGLE = "google"
    SLACK = "slack"
    TELEGRAM = "telegram"
    NOTION = "notion"
    CUSTOM = "custom"


class ConnectorAccount(Base):
    __tablename__ = "connector_accounts"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(255), index=True)
    workspace: Mapped[str] = mapped_column(String(50), index=True)
    provider: Mapped[ConnectorProvider] = mapped_column(
        SqlEnum(ConnectorProvider, native_enum=False),
        index=True,
    )
    external_account_id: Mapped[str] = mapped_column(String(255))
    scopes_json: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    last_synced_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow)
