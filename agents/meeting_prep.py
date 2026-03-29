from dataclasses import dataclass, field


@dataclass(slots=True)
class MeetingPrepInput:
    date: str
    title: str
    attendee: str
    agenda: list[str] = field(default_factory=list)
    attendee_notes: list[str] = field(default_factory=list)
    project_notes: list[str] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)


@dataclass(slots=True)
class MeetingPrepResult:
    summary: str
    attendee_brief: list[str]
    talking_points: list[str]
    risks: list[str]
    suggested_questions: list[str]


def build_meeting_prep(payload: MeetingPrepInput) -> MeetingPrepResult:
    attendee_brief = payload.attendee_notes[:3] or [
        f"Нет дополнительного профиля по участнику {payload.attendee}.",
    ]

    talking_points = payload.agenda[:4] or payload.project_notes[:4] or [
        "Уточнить цель встречи и ожидаемый результат.",
    ]

    risks: list[str] = []
    if not payload.agenda:
        risks.append("Повестка не заполнена, встреча может получиться расплывчатой.")
    if payload.open_questions:
        risks.append(
            f"Есть {len(payload.open_questions)} открытых вопроса, которые стоит закрыть на встрече."
        )
    if not risks:
        risks.append("Критичных рисков по предоставленному контексту не видно.")

    suggested_questions = payload.open_questions[:5] or [
        "Какой конкретный следующий шаг мы фиксируем по итогам встречи?",
        "Что сейчас главный риск или блокер?",
    ]

    summary = (
        f"{payload.date}: подготовка ко встрече «{payload.title}» с участником {payload.attendee}."
    )

    return MeetingPrepResult(
        summary=summary,
        attendee_brief=attendee_brief,
        talking_points=talking_points,
        risks=risks,
        suggested_questions=suggested_questions,
    )
