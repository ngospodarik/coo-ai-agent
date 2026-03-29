from dataclasses import dataclass, field


@dataclass(slots=True)
class DailyBriefInput:
    date: str
    meetings: list[str] = field(default_factory=list)
    unanswered_threads: list[str] = field(default_factory=list)
    priorities: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class DailyBriefResult:
    summary: str
    focus_items: list[str]
    risks: list[str]
    follow_ups: list[str]


def build_daily_brief(payload: DailyBriefInput) -> DailyBriefResult:
    focus_items = payload.priorities[:3] or payload.meetings[:3] or ["Protect focus time for deep work."]
    risks: list[str] = []
    follow_ups: list[str] = []

    if payload.unanswered_threads:
        risks.append(
            f"There are {len(payload.unanswered_threads)} unanswered threads that may block progress."
        )
        follow_ups.extend(f"Reply or defer: {thread}" for thread in payload.unanswered_threads[:5])

    if len(payload.meetings) >= 4:
        risks.append("Calendar is dense today, so context switching may hurt execution.")

    if payload.notes:
        follow_ups.extend(f"Capture in plan: {note}" for note in payload.notes[:3])

    if not risks:
        risks.append("No immediate execution risks detected from the provided context.")

    summary = (
        f"{payload.date}: {len(payload.meetings)} meetings, "
        f"{len(payload.unanswered_threads)} unanswered threads, "
        f"{len(payload.priorities)} stated priorities."
    )

    return DailyBriefResult(
        summary=summary,
        focus_items=focus_items,
        risks=risks,
        follow_ups=follow_ups or ["No follow-ups captured yet."],
    )
