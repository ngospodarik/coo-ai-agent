from enum import StrEnum

from pydantic import BaseModel, Field


class DailyBriefProvider(StrEnum):
    LOCAL = "local"
    OPENAI = "openai"


class DailyBriefContextSource(StrEnum):
    MANUAL = "manual"
    TOOLS = "tools"
    HYBRID = "hybrid"


class DailyBriefRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace: str = Field(min_length=1)
    date: str = Field(min_length=1)
    provider: DailyBriefProvider = DailyBriefProvider.LOCAL
    context_source: DailyBriefContextSource = DailyBriefContextSource.MANUAL
    save_follow_ups: bool = True
    meetings: list[str] = Field(default_factory=list)
    unanswered_threads: list[str] = Field(default_factory=list)
    priorities: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class DailyBriefResponse(BaseModel):
    run_id: str
    provider: str
    context_source: str
    tools_used: list[str]
    summary: str
    focus_items: list[str]
    risks: list[str]
    follow_ups: list[str]
    inbox_items_created: int
    knowledge_used: list[str]


class MeetingPrepRequest(BaseModel):
    user_id: str = Field(min_length=1)
    workspace: str = Field(min_length=1)
    date: str = Field(min_length=1)
    provider: DailyBriefProvider = DailyBriefProvider.LOCAL
    context_source: DailyBriefContextSource = DailyBriefContextSource.MANUAL
    save_follow_ups: bool = True
    title: str = Field(min_length=1)
    attendee: str = Field(min_length=1)
    agenda: list[str] = Field(default_factory=list)
    attendee_notes: list[str] = Field(default_factory=list)
    project_notes: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)


class MeetingPrepResponse(BaseModel):
    run_id: str
    provider: str
    context_source: str
    tools_used: list[str]
    summary: str
    attendee_brief: list[str]
    talking_points: list[str]
    risks: list[str]
    suggested_questions: list[str]
    inbox_items_created: int
    knowledge_used: list[str]
