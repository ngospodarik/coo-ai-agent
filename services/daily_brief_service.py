from enum import StrEnum

from agents.daily_brief import DailyBriefInput, DailyBriefResult, build_daily_brief
from services.openai_responses import OpenAIResponsesService


class DailyBriefProvider(StrEnum):
    LOCAL = "local"
    OPENAI = "openai"


class DailyBriefService:
    def __init__(self, *, openai_service: OpenAIResponsesService | None = None) -> None:
        self.openai_service = openai_service

    def generate(self, payload: DailyBriefInput, *, provider: DailyBriefProvider) -> DailyBriefResult:
        if provider == DailyBriefProvider.LOCAL:
            return build_daily_brief(payload)

        if provider == DailyBriefProvider.OPENAI:
            if self.openai_service is None or not self.openai_service.configured:
                raise RuntimeError("Провайдер OpenAI не настроен.")
            return self.openai_service.generate_daily_brief(payload)

        raise RuntimeError(f"Unsupported provider: {provider}")
