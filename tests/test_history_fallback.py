from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from core.config import settings
from core.audit import try_record_audit_event
from core.db import Base
from core.models.audit_event import AuditEventType
from services.history_service import HistoryService


def test_history_service_reads_local_fallback_when_db_is_missing(tmp_path: Path) -> None:
    history_path = tmp_path / "history.json"
    settings.local_history_path = str(history_path)
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    service = HistoryService(local_history_path=str(history_path))

    with TestingSessionLocal() as db:
        db.close()
        try_record_audit_event(
            db,
            actor_id="user-1",
            workspace="work",
            event_type=AuditEventType.USER_REQUEST,
            summary="Daily brief requested.",
            details={"provider": "local"},
            run_id="run-local-1",
        )

    service = HistoryService(local_history_path=str(history_path))
    with TestingSessionLocal() as db:
        db.close()
        items = service.list_recent_runs_safe(
            db,
            actor_id="user-1",
            workspace="work",
            limit=10,
        )
        details = service.get_run_details_safe(db, run_id="run-local-1")

    assert len(items) == 1
    assert items[0].run_id == "run-local-1"
    assert len(details.events) == 1
