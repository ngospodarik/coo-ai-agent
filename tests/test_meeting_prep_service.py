import pytest

from agents.meeting_prep import MeetingPrepInput
from services.meeting_prep_service import MeetingPrepProvider, MeetingPrepService
from services.openai_responses import OpenAIResponsesService


def test_meeting_prep_service_uses_local_provider() -> None:
    service = MeetingPrepService()

    result = service.generate(
        MeetingPrepInput(
            date="2026-03-29",
            title="Quarterly planning",
            attendee="Anna Petrova",
            agenda=["Приоритеты квартала"],
        ),
        provider=MeetingPrepProvider.LOCAL,
    )

    assert result.talking_points == ["Приоритеты квартала"]


def test_meeting_prep_service_requires_configured_openai_provider() -> None:
    service = MeetingPrepService(
        openai_service=OpenAIResponsesService(
            api_key=None,
            model="gpt-5",
            reasoning_effort="low",
            timeout_seconds=30.0,
        )
    )

    with pytest.raises(RuntimeError, match="не настроен"):
        service.generate(
            MeetingPrepInput(
                date="2026-03-29",
                title="Quarterly planning",
                attendee="Anna Petrova",
            ),
            provider=MeetingPrepProvider.OPENAI,
        )
