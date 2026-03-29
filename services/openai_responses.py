from typing import Any, Protocol

from pydantic import BaseModel, ConfigDict

from agents.daily_brief import DailyBriefInput, DailyBriefResult
from agents.meeting_prep import MeetingPrepInput, MeetingPrepResult


class StructuredResponseClient(Protocol):
    class ResponsesAPI(Protocol):
        def parse(self, **kwargs: Any) -> Any: ...

    @property
    def responses(self) -> ResponsesAPI: ...


class DailyBriefStructuredOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str
    focus_items: list[str]
    risks: list[str]
    follow_ups: list[str]


class OpenAIResponsesService:
    def __init__(
        self,
        *,
        api_key: str | None,
        model: str,
        reasoning_effort: str,
        timeout_seconds: float,
        client: StructuredResponseClient | None = None,
    ) -> None:
        self.api_key = api_key
        self.model = model
        self.reasoning_effort = reasoning_effort
        self.timeout_seconds = timeout_seconds
        self._client = client

    @property
    def configured(self) -> bool:
        return self._client is not None or bool(self.api_key)

    def generate_daily_brief(self, payload: DailyBriefInput) -> DailyBriefResult:
        client = self._get_client()
        response = client.responses.parse(
            model=self.model,
            reasoning={"effort": self.reasoning_effort},
            input=self._build_input(payload),
            text_format=DailyBriefStructuredOutput,
            timeout=self.timeout_seconds,
        )

        parsed = getattr(response, "output_parsed", None)
        if parsed is None:
            raise RuntimeError("OpenAI не вернул структурированный ответ в ожидаемом формате.")

        return DailyBriefResult(
            summary=parsed.summary,
            focus_items=parsed.focus_items,
            risks=parsed.risks,
            follow_ups=parsed.follow_ups,
        )

    def generate_meeting_prep(self, payload: MeetingPrepInput) -> MeetingPrepResult:
        client = self._get_client()
        response = client.responses.parse(
            model=self.model,
            reasoning={"effort": self.reasoning_effort},
            input=self._build_meeting_prep_input(payload),
            text_format=MeetingPrepStructuredOutput,
            timeout=self.timeout_seconds,
        )

        parsed = getattr(response, "output_parsed", None)
        if parsed is None:
            raise RuntimeError("OpenAI не вернул структурированный ответ в ожидаемом формате.")

        return MeetingPrepResult(
            summary=parsed.summary,
            attendee_brief=parsed.attendee_brief,
            talking_points=parsed.talking_points,
            risks=parsed.risks,
            suggested_questions=parsed.suggested_questions,
        )

    def _get_client(self) -> StructuredResponseClient:
        if self._client is not None:
            return self._client

        if not self.api_key:
            raise RuntimeError("Не настроен OpenAI API key.")

        try:
            from openai import OpenAI
        except ModuleNotFoundError as exc:
            raise RuntimeError("OpenAI SDK не установлен.") from exc

        self._client = OpenAI(api_key=self.api_key, timeout=self.timeout_seconds)
        return self._client

    def _build_input(self, payload: DailyBriefInput) -> list[dict[str, str]]:
        prompt = (
            "You are a careful executive copilot. "
            "Return a concise JSON brief using only the provided context. "
            "Do not invent meetings, tasks, commitments, or people. "
            "If information is missing, say so plainly. "
            "Keep focus_items to at most 3 items and follow_ups to at most 5 items."
        )
        context = (
            f"Date: {payload.date}\n"
            f"Meetings: {payload.meetings}\n"
            f"Unanswered threads: {payload.unanswered_threads}\n"
            f"Priorities: {payload.priorities}\n"
            f"Notes: {payload.notes}\n"
        )
        return [
            {"role": "system", "content": prompt},
            {"role": "user", "content": context},
        ]

    def _build_meeting_prep_input(self, payload: MeetingPrepInput) -> list[dict[str, str]]:
        prompt = (
            "Ты аккуратный executive copilot. "
            "Сформируй краткую подготовку ко встрече только на основе переданного контекста. "
            "Не придумывай факты о человеке, проекте или договоренностях. "
            "Дай структурированный ответ и не более 5 suggested_questions."
        )
        context = (
            f"Дата: {payload.date}\n"
            f"Название встречи: {payload.title}\n"
            f"Участник: {payload.attendee}\n"
            f"Повестка: {payload.agenda}\n"
            f"Заметки по участнику: {payload.attendee_notes}\n"
            f"Заметки по проекту: {payload.project_notes}\n"
            f"Открытые вопросы: {payload.open_questions}\n"
        )
        return [
            {"role": "system", "content": prompt},
            {"role": "user", "content": context},
        ]



class MeetingPrepStructuredOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str
    attendee_brief: list[str]
    talking_points: list[str]
    risks: list[str]
    suggested_questions: list[str]
