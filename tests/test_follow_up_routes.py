from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from apps.api.routes.follow_ups import list_follow_ups, update_follow_up_status
from apps.api.schemas.follow_up import FollowUpStatusUpdateRequest
from core.db import Base
from core.models.follow_up import FollowUpPriority, FollowUpSource
from services.follow_up_service import FollowUpService


def test_follow_up_routes_list_and_update() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        item = FollowUpService().create_item(
            db,
            user_id="user-1",
            workspace="work",
            title="Подготовить follow-up письмо",
            details="Создано из теста",
            priority=FollowUpPriority.NORMAL,
            source=FollowUpSource.DAILY_BRIEF,
            source_run_id="run-3",
            source_label="Тестовый бриф",
        )

        listed = list_follow_ups(
            user_id="user-1",
            workspace="work",
            include_done=False,
            limit=20,
            db=db,
            follow_up_service=FollowUpService(),
        )
        updated = update_follow_up_status(
            item_id=item.id,
            request=FollowUpStatusUpdateRequest(
                user_id="user-1",
                workspace="work",
                status="done",
            ),
            db=db,
            follow_up_service=FollowUpService(),
        )

    assert len(listed.items) == 1
    assert listed.items[0].title == "Подготовить follow-up письмо"
    assert updated.status == "done"
