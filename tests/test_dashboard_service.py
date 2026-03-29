from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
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
                title="Weekly review",
                content="Главный риск — распыление команды.",
            )
        ]


def test_dashboard_service_builds_overview() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        MemoryService().create_item(
            db,
            user_id="user-1",
            workspace="work",
            kind=MemoryKind.PROFILE,
            source="test",
            content="Пользователь любит короткие резюме.",
            summary="Любит короткие резюме",
            sensitivity=MemorySensitivity.INTERNAL,
            is_pinned=True,
            confidence=0.8,
        )
        record_audit_event(
            db,
            actor_id="user-1",
            workspace="work",
            event_type=AuditEventType.USER_REQUEST,
            summary="Daily brief requested.",
            details={"provider": "local"},
            run_id="run-1",
        )
        FollowUpService().create_item(
            db,
            user_id="user-1",
            workspace="work",
            title="Ответить финансовому директору",
            details="Создано из теста",
            source_run_id="run-1",
            source_label="Тестовый бриф",
            priority=FollowUpPriority.NORMAL,
            source=FollowUpSource.DAILY_BRIEF,
        )
        KnowledgeService(apple_notes_reader=FakeAppleNotesReader()).ingest_apple_notes(
            db,
            user_id="user-1",
            workspace="work",
        )

        overview = DashboardService().build_overview(db, user_id="user-1", workspace="work")

    assert overview.pinned_memory_count == 1
    assert overview.recent_runs_count == 1
    assert overview.open_follow_ups_count == 1
    assert overview.knowledge_documents_count == 1
    assert overview.knowledge_last_sync_at is not None
    assert overview.profile_memory == ["Любит короткие резюме"]
    assert overview.follow_up_titles == ["Ответить финансовому директору"]
