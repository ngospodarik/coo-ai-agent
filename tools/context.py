from dataclasses import dataclass, field
from typing import Protocol


@dataclass(slots=True)
class DailyBriefContext:
    meetings: list[str] = field(default_factory=list)
    unanswered_threads: list[str] = field(default_factory=list)
    priorities: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    tool_names: list[str] = field(default_factory=list)


@dataclass(slots=True)
class MeetingPrepContext:
    attendee_notes: list[str] = field(default_factory=list)
    project_notes: list[str] = field(default_factory=list)
    tool_names: list[str] = field(default_factory=list)


class CalendarReadTool(Protocol):
    tool_name: str

    def list_events(self, *, user_id: str, workspace: str, date: str) -> list[str]: ...


class EmailReadTool(Protocol):
    tool_name: str

    def list_unanswered_threads(self, *, user_id: str, workspace: str, date: str) -> list[str]: ...


class ContactReadTool(Protocol):
    tool_name: str

    def get_attendee_notes(self, *, user_id: str, workspace: str, attendee: str) -> list[str]: ...


class DocumentReadTool(Protocol):
    tool_name: str

    def get_project_notes(self, *, user_id: str, workspace: str, title: str) -> list[str]: ...


class DailyBriefContextCollector:
    def __init__(
        self,
        *,
        calendar_tool: CalendarReadTool | None = None,
        email_tool: EmailReadTool | None = None,
    ) -> None:
        self.calendar_tool = calendar_tool
        self.email_tool = email_tool

    def collect(self, *, user_id: str, workspace: str, date: str) -> DailyBriefContext:
        context = DailyBriefContext()

        if self.calendar_tool is not None:
            context.meetings = self.calendar_tool.list_events(
                user_id=user_id,
                workspace=workspace,
                date=date,
            )
            context.tool_names.append(self.calendar_tool.tool_name)

        if self.email_tool is not None:
            context.unanswered_threads = self.email_tool.list_unanswered_threads(
                user_id=user_id,
                workspace=workspace,
                date=date,
            )
            context.tool_names.append(self.email_tool.tool_name)

        return context


class MeetingPrepContextCollector:
    def __init__(
        self,
        *,
        contact_tool: ContactReadTool | None = None,
        document_tool: DocumentReadTool | None = None,
    ) -> None:
        self.contact_tool = contact_tool
        self.document_tool = document_tool

    def collect(self, *, user_id: str, workspace: str, attendee: str, title: str) -> MeetingPrepContext:
        context = MeetingPrepContext()

        if self.contact_tool is not None:
            context.attendee_notes = self.contact_tool.get_attendee_notes(
                user_id=user_id,
                workspace=workspace,
                attendee=attendee,
            )
            context.tool_names.append(self.contact_tool.tool_name)

        if self.document_tool is not None:
            context.project_notes = self.document_tool.get_project_notes(
                user_id=user_id,
                workspace=workspace,
                title=title,
            )
            context.tool_names.append(self.document_tool.tool_name)

        return context
