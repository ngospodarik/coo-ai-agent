from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from apps.api.routes.knowledge import (
    ingest_apple_notes,
    ingest_omnifocus,
    ingest_local_notes,
    list_documents,
    list_ingestion_runs,
    search_knowledge,
    sync_knowledge_sources,
)
from apps.api.schemas.knowledge import (
    AppleNotesIngestRequest,
    KnowledgeSyncRequest,
    LocalKnowledgeIngestRequest,
    OmniFocusIngestRequest,
)
from core.db import Base
from services.knowledge_service import (
    AppleNoteRecord,
    AppleNotesReader,
    KnowledgeService,
    OmniFocusReader,
    OmniFocusTaskRecord,
)


class FakeAppleNotesReader(AppleNotesReader):
    def read_notes(self) -> list[AppleNoteRecord]:
        return [
            AppleNoteRecord(
                external_id="note-1",
                account="iCloud",
                folder="Работа",
                title="Board prep",
                content="Нужно зафиксировать три главных риска и owners.",
            )
        ]


class FakeOmniFocusReader(OmniFocusReader):
    def read_tasks(self) -> list[OmniFocusTaskRecord]:
        return [
            OmniFocusTaskRecord(
                external_id="task-1",
                folder="Работа",
                project="Board",
                title="Подготовить talking points",
                note="Собрать статус по рискам и owners.",
                status="available",
                due_date="2026-03-30T09:00:00Z",
                defer_date=None,
                flagged=True,
            )
        ]


def test_knowledge_routes_ingest_and_list(tmp_path: Path) -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    notes_dir = tmp_path / "notes"
    notes_dir.mkdir()
    (notes_dir / "project.md").write_text("# Project memo\n\nMain risk is focus drift.", encoding="utf-8")

    with TestingSessionLocal() as db:
        response = ingest_local_notes(
            request=LocalKnowledgeIngestRequest(
                user_id="user-1",
                workspace="work",
                root_path=str(notes_dir),
            ),
            db=db,
            knowledge_service=KnowledgeService(),
        )
        documents = list_documents(
            user_id="user-1",
            workspace="work",
            limit=20,
            db=db,
            knowledge_service=KnowledgeService(),
        )
        runs = list_ingestion_runs(
            user_id="user-1",
            workspace="work",
            limit=10,
            db=db,
            knowledge_service=KnowledgeService(),
        )

    assert response.run.indexed_count == 1
    assert len(response.documents) == 1
    assert documents.items[0].title == "Project memo"
    assert runs.items[0].status == "completed"


def test_knowledge_routes_ingest_apple_notes_and_list() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    service = KnowledgeService(apple_notes_reader=FakeAppleNotesReader())

    with TestingSessionLocal() as db:
        response = ingest_apple_notes(
            request=AppleNotesIngestRequest(
                user_id="user-1",
                workspace="work",
            ),
            db=db,
            knowledge_service=service,
        )
        documents = list_documents(
            user_id="user-1",
            workspace="work",
            limit=20,
            db=db,
            knowledge_service=service,
        )
        runs = list_ingestion_runs(
            user_id="user-1",
            workspace="work",
            limit=10,
            db=db,
            knowledge_service=service,
        )

    assert response.run.indexed_count == 1
    assert response.documents[0].title == "Board prep"
    assert documents.items[0].source == "apple_notes"
    assert runs.items[0].source == "apple_notes"


def test_knowledge_routes_sync_alias_uses_apple_notes() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    service = KnowledgeService(
        apple_notes_reader=FakeAppleNotesReader(),
        omnifocus_reader=FakeOmniFocusReader(),
    )

    with TestingSessionLocal() as db:
        response = sync_knowledge_sources(
            request=KnowledgeSyncRequest(
                user_id="user-1",
                workspace="work",
            ),
            db=db,
            knowledge_service=service,
        )

    assert len(response.runs) == 2
    assert {item.source for item in response.runs} == {"apple_notes", "omnifocus"}
    assert {item.source for item in response.documents} == {"apple_notes", "omnifocus"}


def test_knowledge_routes_ingest_omnifocus() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    service = KnowledgeService(omnifocus_reader=FakeOmniFocusReader())

    with TestingSessionLocal() as db:
        response = ingest_omnifocus(
            request=OmniFocusIngestRequest(
                user_id="user-1",
                workspace="work",
            ),
            db=db,
            knowledge_service=service,
        )
        documents = list_documents(
            user_id="user-1",
            workspace="work",
            limit=20,
            db=db,
            knowledge_service=service,
        )

    assert response.run.indexed_count == 1
    assert response.documents[0].source == "omnifocus"
    assert documents.items[0].source == "omnifocus"


def test_knowledge_search_returns_relevant_chunks() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    service = KnowledgeService(apple_notes_reader=FakeAppleNotesReader())

    with TestingSessionLocal() as db:
        ingest_apple_notes(
            request=AppleNotesIngestRequest(
                user_id="user-1",
                workspace="work",
            ),
            db=db,
            knowledge_service=service,
        )
        response = search_knowledge(
            user_id="user-1",
            workspace="work",
            query="главных риска",
            limit=5,
            db=db,
            knowledge_service=service,
        )

    assert len(response.items) == 1
    assert response.items[0].title == "Board prep"
    assert response.items[0].score > 0
