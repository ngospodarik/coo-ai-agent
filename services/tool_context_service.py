from enum import StrEnum

from agents.daily_brief import DailyBriefInput
from agents.meeting_prep import MeetingPrepInput
from tools import (
    DailyBriefContext,
    DailyBriefContextCollector,
    MeetingPrepContext,
    MeetingPrepContextCollector,
)


class DailyBriefContextSource(StrEnum):
    MANUAL = "manual"
    TOOLS = "tools"
    HYBRID = "hybrid"


class ToolContextService:
    def __init__(
        self,
        *,
        collector: DailyBriefContextCollector | None = None,
        meeting_prep_collector: MeetingPrepContextCollector | None = None,
    ) -> None:
        self.collector = collector
        self.meeting_prep_collector = meeting_prep_collector

    def build_daily_brief_input(
        self,
        *,
        user_id: str,
        workspace: str,
        date: str,
        source: DailyBriefContextSource,
        manual_meetings: list[str],
        manual_unanswered_threads: list[str],
        manual_priorities: list[str],
        manual_notes: list[str],
    ) -> tuple[DailyBriefInput, DailyBriefContext]:
        tool_context = DailyBriefContext()
        if source in {DailyBriefContextSource.TOOLS, DailyBriefContextSource.HYBRID}:
            if self.collector is None:
                raise RuntimeError("Сборщик контекста из инструментов не настроен.")
            tool_context = self.collector.collect(user_id=user_id, workspace=workspace, date=date)

        if source == DailyBriefContextSource.MANUAL:
            return (
                DailyBriefInput(
                    date=date,
                    meetings=manual_meetings,
                    unanswered_threads=manual_unanswered_threads,
                    priorities=manual_priorities,
                    notes=manual_notes,
                ),
                tool_context,
            )

        if source == DailyBriefContextSource.TOOLS:
            return (
                DailyBriefInput(
                    date=date,
                    meetings=tool_context.meetings,
                    unanswered_threads=tool_context.unanswered_threads,
                    priorities=manual_priorities,
                    notes=manual_notes,
                ),
                tool_context,
            )

        return (
            DailyBriefInput(
                date=date,
                meetings=manual_meetings or tool_context.meetings,
                unanswered_threads=manual_unanswered_threads or tool_context.unanswered_threads,
                priorities=manual_priorities,
                notes=manual_notes,
            ),
            tool_context,
        )

    def build_meeting_prep_input(
        self,
        *,
        user_id: str,
        workspace: str,
        date: str,
        title: str,
        attendee: str,
        source: DailyBriefContextSource,
        manual_agenda: list[str],
        manual_attendee_notes: list[str],
        manual_project_notes: list[str],
        manual_open_questions: list[str],
    ) -> tuple[MeetingPrepInput, MeetingPrepContext]:
        tool_context = MeetingPrepContext()
        if source in {DailyBriefContextSource.TOOLS, DailyBriefContextSource.HYBRID}:
            if self.meeting_prep_collector is None:
                raise RuntimeError("Сборщик контекста для подготовки ко встрече не настроен.")
            tool_context = self.meeting_prep_collector.collect(
                user_id=user_id,
                workspace=workspace,
                attendee=attendee,
                title=title,
            )

        if source == DailyBriefContextSource.MANUAL:
            return (
                MeetingPrepInput(
                    date=date,
                    title=title,
                    attendee=attendee,
                    agenda=manual_agenda,
                    attendee_notes=manual_attendee_notes,
                    project_notes=manual_project_notes,
                    open_questions=manual_open_questions,
                ),
                tool_context,
            )

        if source == DailyBriefContextSource.TOOLS:
            return (
                MeetingPrepInput(
                    date=date,
                    title=title,
                    attendee=attendee,
                    agenda=manual_agenda,
                    attendee_notes=tool_context.attendee_notes,
                    project_notes=tool_context.project_notes,
                    open_questions=manual_open_questions,
                ),
                tool_context,
            )

        return (
            MeetingPrepInput(
                date=date,
                title=title,
                attendee=attendee,
                agenda=manual_agenda,
                attendee_notes=manual_attendee_notes or tool_context.attendee_notes,
                project_notes=manual_project_notes or tool_context.project_notes,
                open_questions=manual_open_questions,
            ),
            tool_context,
        )
