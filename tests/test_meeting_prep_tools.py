from services.tool_context_service import DailyBriefContextSource, ToolContextService
from tools import DemoContactReadTool, DemoDocumentReadTool, MeetingPrepContextCollector


def test_meeting_prep_tool_context_uses_demo_tools() -> None:
    service = ToolContextService(
        meeting_prep_collector=MeetingPrepContextCollector(
            contact_tool=DemoContactReadTool(),
            document_tool=DemoDocumentReadTool(),
        )
    )

    payload, tool_context = service.build_meeting_prep_input(
        user_id="user-1",
        workspace="work",
        date="2026-03-29",
        title="Quarterly planning",
        attendee="Anna Petrova",
        source=DailyBriefContextSource.TOOLS,
        manual_agenda=["Приоритеты квартала"],
        manual_attendee_notes=[],
        manual_project_notes=[],
        manual_open_questions=["Что главный риск?"],
    )

    assert payload.attendee_notes
    assert payload.project_notes
    assert tool_context.tool_names == ["contacts.read.demo", "documents.search.demo"]
