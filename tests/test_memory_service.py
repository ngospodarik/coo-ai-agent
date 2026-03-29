from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from core.db import Base
from core.models.memory_item import MemoryKind, MemorySensitivity
from services.memory_service import MemoryService


def test_memory_service_create_and_list_items() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)
    service = MemoryService()

    with TestingSessionLocal() as db:
        service.create_item(
            db,
            user_id="user-1",
            workspace="work",
            kind=MemoryKind.PROFILE,
            source="test",
            content="Пользователь любит короткие резюме.",
            summary="Предпочитает короткие резюме",
            sensitivity=MemorySensitivity.INTERNAL,
            is_pinned=True,
            confidence=0.9,
        )
        items = service.list_items(db, user_id="user-1", workspace="work")

    assert len(items) == 1
    assert items[0].summary == "Предпочитает короткие резюме"


def test_memory_service_returns_context_snippets() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)
    service = MemoryService()

    with TestingSessionLocal() as db:
        service.create_item(
            db,
            user_id="user-1",
            workspace="work",
            kind=MemoryKind.PROJECT,
            source="test",
            content="Главный риск проекта — распыление команды.",
            summary="Риск: распыление команды",
            sensitivity=MemorySensitivity.INTERNAL,
            is_pinned=True,
            confidence=0.8,
        )
        snippets = service.get_context_snippets(
            db,
            user_id="user-1",
            workspace="work",
            kind=MemoryKind.PROJECT,
        )

    assert snippets == ["Риск: распыление команды"]
