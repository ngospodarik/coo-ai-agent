from services.tool_context_service import DailyBriefContextSource, ToolContextService
from tools import DailyBriefContextCollector, DemoCalendarReadTool, DemoEmailReadTool


def test_tool_context_service_uses_demo_tools() -> None:
    service = ToolContextService(
        collector=DailyBriefContextCollector(
            calendar_tool=DemoCalendarReadTool(),
            email_tool=DemoEmailReadTool(),
        )
    )

    payload, tool_context = service.build_daily_brief_input(
        user_id="user-1",
        workspace="work",
        date="2026-03-29",
        source=DailyBriefContextSource.TOOLS,
        manual_meetings=[],
        manual_unanswered_threads=[],
        manual_priorities=["Finish roadmap"],
        manual_notes=["Review hiring plan"],
    )

    assert payload.meetings == [
        "09:00 Team standup",
        "11:00 Product planning",
        "16:00 Client follow-up",
    ]
    assert payload.unanswered_threads == [
        "Budget approval thread",
        "Reply to client proposal",
    ]
    assert payload.priorities == ["Finish roadmap"]
    assert tool_context.tool_names == ["calendar.read.demo", "email.read.demo"]


def test_tool_context_service_hybrid_prefers_manual_values() -> None:
    service = ToolContextService(
        collector=DailyBriefContextCollector(
            calendar_tool=DemoCalendarReadTool(),
            email_tool=DemoEmailReadTool(),
        )
    )

    payload, tool_context = service.build_daily_brief_input(
        user_id="user-1",
        workspace="work",
        date="2026-03-29",
        source=DailyBriefContextSource.HYBRID,
        manual_meetings=["Custom meeting"],
        manual_unanswered_threads=[],
        manual_priorities=[],
        manual_notes=[],
    )

    assert payload.meetings == ["Custom meeting"]
    assert payload.unanswered_threads == [
        "Budget approval thread",
        "Reply to client proposal",
    ]
    assert tool_context.tool_names == ["calendar.read.demo", "email.read.demo"]
