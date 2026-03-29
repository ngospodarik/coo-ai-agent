from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from core.db import Base
from core.models.memory_item import MemoryKind, MemorySensitivity
from services.memory_service import MemoryService


def test_memory_service_falls_back_to_local_file_when_db_is_missing(tmp_path: Path) -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    service = MemoryService(local_memory_path=str(tmp_path / "memory.json"))

    with TestingSessionLocal() as db:
        db.close()

        item = service.create_item_with_fallback(
            db,
            user_id="user-1",
            workspace="work",
            kind=MemoryKind.PROFILE,
            source="test",
            content="Пользователь любит короткие резюме.",
            summary="Любит короткие резюме",
            sensitivity=MemorySensitivity.INTERNAL,
            is_pinned=True,
            confidence=0.9,
        )
        items = service.list_items_with_fallback(db, user_id="user-1", workspace="work")
        snippets = service.get_context_snippets_with_fallback(
            db,
            user_id="user-1",
            workspace="work",
            kind=MemoryKind.PROFILE,
        )
        deleted = service.delete_item_with_fallback(db, item_id=item.id)

    assert item.summary == "Любит короткие резюме"
    assert len(items) == 1
    assert snippets == ["Любит короткие резюме"]
    assert deleted is True
