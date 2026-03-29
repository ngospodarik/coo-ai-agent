from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class FollowUpStatus(StrEnum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    SNOOZED = "snoozed"


class FollowUpRead(BaseModel):
    id: str
    title: str
    details: str
    status: str
    priority: str
    source: str
    source_run_id: str | None = None
    source_label: str | None = None
    completed_at: datetime | str | None = None
    created_at: datetime | str
    updated_at: datetime | str


class FollowUpListResponse(BaseModel):
    items: list[FollowUpRead]


class FollowUpStatusUpdateRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace: str = Field(min_length=1)
    status: FollowUpStatus
