from enum import StrEnum

from agents.meeting_prep import MeetingPrepInput, MeetingPrepResult, build_meeting_prep
from services.openai_responses import OpenAIResponsesService


class MeetingPrepProvider(StrEnum):
    LOCAL = "local"
    OPENAI = "openai"


class MeetingPrepService:
    def __init__(self, *, openai_service: OpenAIResponsesService | None = None) -> None:
        self.openai_service = openai_service

    def generate(self, payload: MeetingPrepInput, *, provider: MeetingPrepProvider) -> MeetingPrepResult:
        if provider == MeetingPrepProvider.LOCAL:
            return build_meeting_prep(payload)

        if provider == MeetingPrepProvider.OPENAI:
            if self.openai_service is None or not self.openai_service.configured:
                raise RuntimeError("Провайдер OpenAI не настроен.")
            return self.openai_service.generate_meeting_prep(payload)

        raise RuntimeError(f"Unsupported provider: {provider}")
