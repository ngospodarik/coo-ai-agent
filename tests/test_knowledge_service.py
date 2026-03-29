from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

import core.models  # noqa: F401
from core.db import Base
from core.models.knowledge import DocumentChunk, IngestionStatus, KnowledgeSource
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
                title="Hiring plan",
                content="Нужно сузить воронку найма и назначить owner'ов.",
            ),
            AppleNoteRecord(
                external_id="note-2",
                account="iCloud",
                folder="Личное",
                title="Weekly review",
                content="Проверить незакрытые commitments и поездку.",
            ),
        ]


class FakeOmniFocusReader(OmniFocusReader):
    def read_tasks(self) -> list[OmniFocusTaskRecord]:
        return [
            OmniFocusTaskRecord(
                external_id="task-1",
                folder="Работа",
                project="Hiring",
                title="Подтвердить hiring plan",
                note="Свести открытые роли и назначить owner'ов.",
                status="available",
                due_date="2026-03-30T09:00:00Z",
                defer_date=None,
                flagged=True,
            ),
            OmniFocusTaskRecord(
                external_id="task-2",
                folder="Личное",
                project="Weekly review",
                title="Закрыть личные хвосты",
                note="Проверить commitments и поездку.",
                status="available",
                due_date=None,
                defer_date=None,
                flagged=False,
            ),
        ]


def test_knowledge_service_ingests_local_notes(tmp_path: Path) -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    notes_dir = tmp_path / "notes"
    notes_dir.mkdir()
    (notes_dir / "plan.md").write_text(
        "# План недели\n\nСфокусироваться на hiring plan.\n\nПодготовить встречу с партнером.",
        encoding="utf-8",
    )
    (notes_dir / "ideas.txt").write_text(
        "Нужно сократить число параллельных инициатив.\n\nСделать еженедельный обзор.",
        encoding="utf-8",
    )

    with TestingSessionLocal() as db:
        summary = KnowledgeService().ingest_local_notes(
            db,
            user_id="user-1",
            workspace="work",
            root_path=str(notes_dir),
        )
        documents = KnowledgeService().list_documents(db, user_id="user-1", workspace="work")
        chunks = db.scalars(select(DocumentChunk)).all()

    assert summary.run.status == IngestionStatus.COMPLETED
    assert summary.run.discovered_count == 2
    assert summary.run.indexed_count == 2
    assert len(documents) == 2
    assert len(chunks) >= 2
    assert {item.title for item in documents} == {"План недели", "Нужно сократить число параллельных инициатив."}


def test_knowledge_service_ingests_apple_notes() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    service = KnowledgeService(apple_notes_reader=FakeAppleNotesReader())

    with TestingSessionLocal() as db:
        summary = service.ingest_apple_notes(
            db,
            user_id="user-1",
            workspace="work",
        )
        documents = service.list_documents(db, user_id="user-1", workspace="work")
        chunks = db.scalars(select(DocumentChunk)).all()

    assert summary.run.status == IngestionStatus.COMPLETED
    assert summary.run.source == KnowledgeSource.APPLE_NOTES
    assert summary.run.discovered_count == 2
    assert len(documents) == 2
    assert len(chunks) >= 2
    assert {item.source for item in documents} == {KnowledgeSource.APPLE_NOTES}


def test_knowledge_service_ingests_omnifocus() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    service = KnowledgeService(omnifocus_reader=FakeOmniFocusReader())

    with TestingSessionLocal() as db:
        summary = service.ingest_omnifocus(
            db,
            user_id="user-1",
            workspace="work",
        )
        documents = service.list_documents(db, user_id="user-1", workspace="work")
        chunks = db.scalars(select(DocumentChunk)).all()

    assert summary.run.status == IngestionStatus.COMPLETED
    assert summary.run.source == KnowledgeSource.OMNIFOCUS
    assert summary.run.discovered_count == 2
    assert len(documents) == 2
    assert len(chunks) >= 2
    assert {item.source for item in documents} == {KnowledgeSource.OMNIFOCUS}


def test_knowledge_service_syncs_notes_and_omnifocus() -> None:
    engine = create_engine("sqlite:///:memory:")
    TestingSessionLocal = sessionmaker(bind=engine, class_=Session)
    Base.metadata.create_all(bind=engine)

    service = KnowledgeService(
        apple_notes_reader=FakeAppleNotesReader(),
        omnifocus_reader=FakeOmniFocusReader(),
    )

    with TestingSessionLocal() as db:
        summary = service.sync_sources(
            db,
            user_id="user-1",
            workspace="work",
        )
        documents = service.list_documents(db, user_id="user-1", workspace="work", limit=20)
        run_sources = {item.source for item in summary.runs}
        document_sources = {item.source for item in documents}

    assert len(summary.runs) == 2
    assert run_sources == {
        KnowledgeSource.APPLE_NOTES,
        KnowledgeSource.OMNIFOCUS,
    }
    assert len(summary.documents) == 4
    assert document_sources == {
        KnowledgeSource.APPLE_NOTES,
        KnowledgeSource.OMNIFOCUS,
    }
