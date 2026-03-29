from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from core.db import Base
from core.models.follow_up import FollowUpPriority, FollowUpSource, FollowUpStatus
from services.follow_up_service import FollowUpService


def test_follow_up_service_create_list_and_update() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        service = FollowUpService()
        created = service.create_item(
            db,
            user_id="user-1",
            workspace="work",
            title="Ответить по бюджету",
            details="Создано из теста",
            priority=FollowUpPriority.HIGH,
            source=FollowUpSource.DAILY_BRIEF,
            source_run_id="run-1",
            source_label="Тест",
        )
        items = service.list_items(db, user_id="user-1", workspace="work")
        updated = service.update_status(db, item_id=created.id, status=FollowUpStatus.DONE)

    assert len(items) == 1
    assert items[0].title == "Ответить по бюджету"
    assert updated is not None
    assert updated.status == FollowUpStatus.DONE
    assert updated.completed_at is not None


def test_follow_up_service_falls_back_to_local_file(tmp_path: Path) -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    service = FollowUpService(local_follow_ups_path=str(tmp_path / "follow-ups.json"))

    with TestingSessionLocal() as db:
        created = service.create_items_with_fallback(
            db,
            user_id="user-2",
            workspace="personal",
            items=service.build_daily_brief_items(
                date="2026-03-29",
                run_id="run-fallback",
                suggestions=["Купить билеты"],
            ),
        )
        listed = service.list_items_with_fallback(
            db,
            user_id="user-2",
            workspace="personal",
        )
        updated = service.update_status_with_fallback(
            db,
            item_id=created[0].id,
            status=FollowUpStatus.IN_PROGRESS,
        )

    assert len(created) == 1
    assert len(listed) == 1
    assert listed[0].title == "Купить билеты"
    assert updated is not None
    assert updated.status == FollowUpStatus.IN_PROGRESS
