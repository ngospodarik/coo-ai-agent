import pytest

from agents.daily_brief import DailyBriefInput
from services.daily_brief_service import DailyBriefProvider, DailyBriefService
from services.openai_responses import OpenAIResponsesService


def test_daily_brief_service_uses_local_provider() -> None:
    service = DailyBriefService()

    result = service.generate(
        DailyBriefInput(
            date="2026-03-29",
            priorities=["Prepare board memo"],
        ),
        provider=DailyBriefProvider.LOCAL,
    )

    assert result.focus_items == ["Prepare board memo"]


def test_daily_brief_service_requires_configured_openai_provider() -> None:
    service = DailyBriefService(
        openai_service=OpenAIResponsesService(
            api_key=None,
            model="gpt-5",
            reasoning_effort="low",
            timeout_seconds=30.0,
        )
    )

    with pytest.raises(RuntimeError, match="не настроен"):
        service.generate(
            DailyBriefInput(date="2026-03-29"),
            provider=DailyBriefProvider.OPENAI,
        )
