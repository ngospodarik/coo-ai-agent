from types import SimpleNamespace

from agents.daily_brief import DailyBriefInput
from services.openai_responses import OpenAIResponsesService


class FakeResponsesAPI:
    def __init__(self) -> None:
        self.last_kwargs = None

    def parse(self, **kwargs):
        self.last_kwargs = kwargs
        parsed = SimpleNamespace(
            summary="Model summary",
            focus_items=["Focus A"],
            risks=["Risk A"],
            follow_ups=["Follow-up A"],
        )
        return SimpleNamespace(output_parsed=parsed)


class FakeOpenAIClient:
    def __init__(self) -> None:
        self.responses = FakeResponsesAPI()


def test_generate_daily_brief_uses_structured_responses() -> None:
    fake_client = FakeOpenAIClient()
    service = OpenAIResponsesService(
        api_key="test-key",
        model="gpt-5",
        reasoning_effort="low",
        timeout_seconds=30.0,
        client=fake_client,
    )

    result = service.generate_daily_brief(
        DailyBriefInput(
            date="2026-03-29",
            meetings=["Board sync"],
            unanswered_threads=["Reply to legal"],
            priorities=["Finalize plan"],
            notes=["Ask for budget sign-off"],
        )
    )

    assert result.summary == "Model summary"
    assert fake_client.responses.last_kwargs["model"] == "gpt-5"
    assert fake_client.responses.last_kwargs["reasoning"] == {"effort": "low"}
    assert fake_client.responses.last_kwargs["text_format"].__name__ == "DailyBriefStructuredOutput"
