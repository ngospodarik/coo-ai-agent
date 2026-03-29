from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from apps.api.routes.history import get_history_run, list_history
from core.audit import record_audit_event
from core.db import Base
from core.models.audit_event import AuditEventType
from services.history_service import HistoryService


def test_history_routes_return_recent_runs_and_details() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        record_audit_event(
            db,
            actor_id="user-1",
            workspace="work",
            event_type=AuditEventType.USER_REQUEST,
            summary="Daily brief requested.",
            details={"provider": "local"},
            run_id="run-123",
        )
        record_audit_event(
            db,
            actor_id="user-1",
            workspace="work",
            event_type=AuditEventType.TOOL_RESULT,
            summary="Daily brief generated.",
            details={"tools_used": []},
            run_id="run-123",
        )

        history = list_history(
            user_id="user-1",
            workspace="work",
            limit=10,
            db=db,
            history_service=HistoryService(),
        )
        details = get_history_run(
            run_id="run-123",
            db=db,
            history_service=HistoryService(),
        )

    assert len(history.items) == 1
    assert history.items[0].run_id == "run-123"
    assert len(details.events) == 2
