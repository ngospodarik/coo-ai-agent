from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from apps.api.routes.dashboard import get_dashboard
from core.audit import record_audit_event
from core.db import Base
from core.models.audit_event import AuditEventType
from core.models.follow_up import FollowUpPriority, FollowUpSource
from core.models.memory_item import MemoryKind, MemorySensitivity
from services.dashboard_service import DashboardService
from services.follow_up_service import FollowUpService
from services.knowledge_service import AppleNoteRecord, AppleNotesReader, KnowledgeService
from services.memory_service import MemoryService


class FakeAppleNotesReader(AppleNotesReader):
    def read_notes(self) -> list[AppleNoteRecord]:
        return [
            AppleNoteRecord(
                external_id="note-1",
                account="iCloud",
                folder="Работа",
                title="Project memo",
                content="Главный риск — распыление команды.",
            )
        ]


def test_dashboard_route_returns_overview() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        MemoryService().create_item(
            db,
            user_id="user-1",
            workspace="work",
            kind=MemoryKind.PROJECT,
            source="test",
            content="Главный риск — распыление команды.",
            summary="Риск распыления команды",
            sensitivity=MemorySensitivity.INTERNAL,
            is_pinned=True,
            confidence=0.9,
        )
        record_audit_event(
            db,
            actor_id="user-1",
            workspace="work",
            event_type=AuditEventType.USER_REQUEST,
            summary="Meeting prep requested.",
            details={"provider": "local"},
            run_id="run-2",
        )
        FollowUpService().create_item(
            db,
            user_id="user-1",
            workspace="work",
            title="Обсудить риск распыления команды",
            details="Создано из теста",
            source_run_id="run-2",
            source_label="Тестовая подготовка",
            priority=FollowUpPriority.HIGH,
            source=FollowUpSource.MEETING_PREP,
        )
        KnowledgeService(apple_notes_reader=FakeAppleNotesReader()).ingest_apple_notes(
            db,
            user_id="user-1",
            workspace="work",
        )

        response = get_dashboard(
            user_id="user-1",
            workspace="work",
            db=db,
            dashboard_service=DashboardService(),
        )

    assert response.user_id == "user-1"
    assert response.recent_runs_count == 1
    assert response.open_follow_ups_count == 1
    assert response.knowledge_documents_count == 1
    assert response.knowledge_last_sync_at is not None
    assert response.project_memory == ["Риск распыления команды"]
