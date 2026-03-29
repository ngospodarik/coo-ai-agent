from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from apps.api.routes.memory import create_memory_item, delete_memory_item, list_memory_items
from apps.api.schemas.memory import MemoryDeleteRequest, MemoryItemCreateRequest
from core.db import Base
from services.memory_service import MemoryService


def test_memory_routes_create_list_delete() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)
    memory_service = MemoryService()

    request = MemoryItemCreateRequest(
        user_id="user-1",
        workspace="work",
        kind="profile",
        source="web-ui",
        summary="Любит четкие договоренности",
        content="Пользователь предпочитает короткие решения и конкретные owner'ы.",
        sensitivity="internal",
        is_pinned=True,
        confidence=0.8,
    )

    with TestingSessionLocal() as db:
        created = create_memory_item(request=request, db=db, memory_service=memory_service)
        listed = list_memory_items(
            user_id="user-1",
            workspace="work",
            limit=20,
            db=db,
            memory_service=memory_service,
        )
        delete_memory_item(
            created.id,
            request=MemoryDeleteRequest(user_id="user-1", workspace="work"),
            db=db,
            memory_service=memory_service,
        )

    assert created.summary == "Любит четкие договоренности"
    assert len(listed.items) == 1
