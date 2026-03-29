from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from agents.daily_brief import DailyBriefResult
from agents.meeting_prep import MeetingPrepResult
from apps.api.routes.agent_runs import run_daily_brief
from apps.api.routes.agent_runs import run_meeting_prep
from apps.api.schemas.agent_run import DailyBriefContextSource
from apps.api.schemas.agent_run import DailyBriefProvider as DailyBriefAPIProvider
from apps.api.schemas.agent_run import DailyBriefRequest
from apps.api.schemas.agent_run import MeetingPrepRequest
from core.db import Base
from core.models.memory_item import MemoryKind, MemorySensitivity
from core.models.audit_event import AuditEvent
from policies import PolicyEngine
from services.daily_brief_service import DailyBriefService
from services.follow_up_service import FollowUpService
from services.knowledge_service import KnowledgeService
from services.memory_service import MemoryService
from services.meeting_prep_service import MeetingPrepService
from services.tool_context_service import ToolContextService
from tools import (
    DailyBriefContextCollector,
    DemoCalendarReadTool,
    DemoContactReadTool,
    DemoDocumentReadTool,
    DemoEmailReadTool,
    MeetingPrepContextCollector,
)


class FakeOpenAIDailyBriefService:
    def generate(self, payload, *, provider):
        assert provider.value == "openai"
        return DailyBriefResult(
            summary=f"AI summary for {payload.date}",
            focus_items=["AI focus"],
            risks=["AI risk"],
            follow_ups=["AI follow-up"],
        )


class FakeOpenAIMeetingPrepService:
    def generate(self, payload, *, provider):
        assert provider.value == "openai"
        return MeetingPrepResult(
            summary=f"AI prep for {payload.title}",
            attendee_brief=["AI attendee brief"],
            talking_points=["AI talking point"],
            risks=["AI risk"],
            suggested_questions=["AI question"],
        )


def test_run_daily_brief_records_audit_events() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    request = DailyBriefRequest(
        user_id="user-1",
        workspace="work",
        date="2026-03-29",
        provider=DailyBriefAPIProvider.LOCAL,
        context_source=DailyBriefContextSource.MANUAL,
        meetings=["1:1 with team", "Client sync"],
        unanswered_threads=["Budget follow-up"],
        priorities=["Prepare quarterly plan"],
        notes=["Check proposal before noon"],
    )

    with TestingSessionLocal() as db:
        MemoryService().create_item(
            db,
            user_id="user-1",
            workspace="work",
            kind=MemoryKind.PROFILE,
            source="test",
            content="Пользователь предпочитает короткие резюме.",
            summary="Предпочитает короткие резюме",
            sensitivity=MemorySensitivity.INTERNAL,
            is_pinned=True,
            confidence=0.8,
        )
        response = run_daily_brief(
            request=request,
            db=db,
            engine=PolicyEngine(),
            daily_brief_service=DailyBriefService(),
            tool_context_service=ToolContextService(),
            memory_service=MemoryService(),
            follow_up_service=FollowUpService(),
            knowledge_service=KnowledgeService(),
        )
        audit_events = db.scalars(select(AuditEvent)).all()

    assert response.summary.startswith("2026-03-29:")
    assert response.provider == "local"
    assert response.context_source == "manual"
    assert response.tools_used == []
    assert response.focus_items == ["Prepare quarterly plan"]
    assert response.inbox_items_created == len(response.follow_ups)
    assert response.knowledge_used == []
    assert len(audit_events) == 4


def test_run_daily_brief_with_openai_provider() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    request = DailyBriefRequest(
        user_id="user-1",
        workspace="work",
        date="2026-03-29",
        provider=DailyBriefAPIProvider.OPENAI,
        context_source=DailyBriefContextSource.MANUAL,
        priorities=["Prepare investor note"],
    )

    with TestingSessionLocal() as db:
        response = run_daily_brief(
            request=request,
            db=db,
            engine=PolicyEngine(),
            daily_brief_service=FakeOpenAIDailyBriefService(),
            tool_context_service=ToolContextService(),
            memory_service=MemoryService(),
            follow_up_service=FollowUpService(),
            knowledge_service=KnowledgeService(),
        )
        audit_events = db.scalars(select(AuditEvent)).all()

    assert response.provider == "openai"
    assert response.context_source == "manual"
    assert response.summary == "AI summary for 2026-03-29"
    assert response.inbox_items_created == 1
    assert response.knowledge_used == []
    assert len(audit_events) == 4


def test_run_daily_brief_with_tool_context() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    request = DailyBriefRequest(
        user_id="user-1",
        workspace="work",
        date="2026-03-29",
        provider=DailyBriefAPIProvider.LOCAL,
        context_source=DailyBriefContextSource.TOOLS,
        priorities=["Ship hiring plan"],
        notes=["Keep afternoon free for deep work"],
    )

    tool_context_service = ToolContextService(
        collector=DailyBriefContextCollector(
            calendar_tool=DemoCalendarReadTool(),
            email_tool=DemoEmailReadTool(),
        )
    )

    with TestingSessionLocal() as db:
        response = run_daily_brief(
            request=request,
            db=db,
            engine=PolicyEngine(),
            daily_brief_service=DailyBriefService(),
            tool_context_service=tool_context_service,
            memory_service=MemoryService(),
            follow_up_service=FollowUpService(),
            knowledge_service=KnowledgeService(),
        )

    assert response.context_source == "tools"
    assert response.tools_used == ["calendar.read.demo", "email.read.demo"]
    assert response.focus_items == ["Ship hiring plan"]
    assert "Budget approval thread" in " ".join(response.follow_ups)
    assert response.knowledge_used == []


def test_run_meeting_prep_with_tool_context() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    request = MeetingPrepRequest(
        user_id="user-1",
        workspace="work",
        date="2026-03-29",
        provider=DailyBriefAPIProvider.LOCAL,
        context_source=DailyBriefContextSource.TOOLS,
        title="Quarterly planning",
        attendee="Anna Petrova",
        agenda=["Приоритеты квартала"],
        open_questions=["Что главный риск?"],
    )

    tool_context_service = ToolContextService(
        collector=DailyBriefContextCollector(
            calendar_tool=DemoCalendarReadTool(),
            email_tool=DemoEmailReadTool(),
        ),
        meeting_prep_collector=MeetingPrepContextCollector(
            contact_tool=DemoContactReadTool(),
            document_tool=DemoDocumentReadTool(),
        ),
    )

    with TestingSessionLocal() as db:
        MemoryService().create_item(
            db,
            user_id="user-1",
            workspace="work",
            kind=MemoryKind.PROJECT,
            source="test",
            content="Главный риск — слишком много параллельных инициатив.",
            summary="Риск: слишком много параллельных инициатив",
            sensitivity=MemorySensitivity.INTERNAL,
            is_pinned=True,
            confidence=0.8,
        )
        response = run_meeting_prep(
            request=request,
            db=db,
            engine=PolicyEngine(),
            meeting_prep_service=MeetingPrepService(),
            tool_context_service=tool_context_service,
            memory_service=MemoryService(),
            follow_up_service=FollowUpService(),
            knowledge_service=KnowledgeService(),
        )

    assert response.context_source == "tools"
    assert response.tools_used == ["contacts.read.demo", "documents.search.demo"]
    assert response.talking_points[0] == "Приоритеты квартала"
    assert response.inbox_items_created == len(response.suggested_questions)
    assert response.knowledge_used == []


def test_run_meeting_prep_with_openai_provider() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    request = MeetingPrepRequest(
        user_id="user-1",
        workspace="work",
        date="2026-03-29",
        provider=DailyBriefAPIProvider.OPENAI,
        context_source=DailyBriefContextSource.MANUAL,
        title="Partner sync",
        attendee="Alex Ivanov",
        agenda=["Следующие шаги"],
    )

    with TestingSessionLocal() as db:
        response = run_meeting_prep(
            request=request,
            db=db,
            engine=PolicyEngine(),
            meeting_prep_service=FakeOpenAIMeetingPrepService(),
            tool_context_service=ToolContextService(),
            memory_service=MemoryService(),
            follow_up_service=FollowUpService(),
            knowledge_service=KnowledgeService(),
        )

    assert response.provider == "openai"
    assert response.summary == "AI prep for Partner sync"
    assert response.inbox_items_created == 1
    assert response.knowledge_used == []
