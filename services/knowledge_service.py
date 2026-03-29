from __future__ import annotations

import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Protocol
from uuid import uuid4

from sqlalchemy import Select, delete, select
from sqlalchemy.orm import Session

from core.models.common import utcnow
from core.models.knowledge import (
    Document,
    DocumentChunk,
    IngestionRun,
    IngestionStatus,
    KnowledgeSource,
)


SUPPORTED_NOTE_SUFFIXES = {".md", ".txt"}
SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
APPLE_NOTES_SCRIPT = SCRIPTS_DIR / "apple_notes_export.js"
OMNIFOCUS_SCRIPT = SCRIPTS_DIR / "omnifocus_export.js"


class KnowledgeRecord(Protocol):
    external_id: str
    title: str
    content: str

    @property
    def source_path(self) -> str: ...


@dataclass(slots=True)
class AppleNoteRecord:
    external_id: str
    account: str
    folder: str
    title: str
    content: str

    @property
    def source_path(self) -> str:
        return f"{self.account}/{self.folder}/{self.title}"


@dataclass(slots=True)
class OmniFocusTaskRecord:
    external_id: str
    folder: str
    project: str
    title: str
    note: str
    status: str
    due_date: str | None
    defer_date: str | None
    flagged: bool

    @property
    def source_path(self) -> str:
        parts = [part for part in (self.folder, self.project, self.title) if part]
        return " / ".join(parts) or self.title

    @property
    def content(self) -> str:
        lines = [f"Задача: {self.title}"]
        if self.project:
            lines.append(f"Проект: {self.project}")
        if self.folder:
            lines.append(f"Папка: {self.folder}")
        lines.append(f"Статус: {self.status}")
        lines.append(f"Помечено флагом: {'да' if self.flagged else 'нет'}")
        if self.defer_date:
            lines.append(f"Старт: {self.defer_date}")
        if self.due_date:
            lines.append(f"Дедлайн: {self.due_date}")
        if self.note.strip():
            lines.append("")
            lines.append(self.note.strip())
        return "\n".join(lines).strip()


@dataclass(slots=True)
class IngestionSummary:
    run: IngestionRun
    documents: list[Document]


@dataclass(slots=True)
class SyncSummary:
    runs: list[IngestionRun]
    documents: list[Document]


@dataclass(slots=True)
class RetrievedKnowledgeChunk:
    document_id: str
    title: str
    source: KnowledgeSource
    source_path: str
    chunk_index: int
    content: str
    score: int


class AppleNotesReader:
    def __init__(self, *, script_path: Path | None = None) -> None:
        self.script_path = script_path or APPLE_NOTES_SCRIPT

    def read_notes(self) -> list[AppleNoteRecord]:
        if not self.script_path.exists():
            raise RuntimeError("Скрипт экспорта Apple Notes не найден.")

        payload = self._run_script(
            self.script_path,
            unavailable_message="Команда osascript недоступна. Эта интеграция работает только на macOS.",
            access_error_message="Не удалось получить доступ к Apple Notes. Проверь разрешения macOS.",
        )
        return [
            AppleNoteRecord(
                external_id=item["external_id"],
                account=item["account"],
                folder=item["folder"],
                title=item["title"],
                content=item["content"],
            )
            for item in payload
        ]

    def _run_script(
        self,
        script_path: Path,
        *,
        unavailable_message: str,
        access_error_message: str,
    ) -> list[dict[str, object]]:
        try:
            completed = subprocess.run(
                ["osascript", "-l", "JavaScript", str(script_path)],
                capture_output=True,
                text=True,
                check=True,
            )
        except FileNotFoundError as exc:
            raise RuntimeError(unavailable_message) from exc
        except subprocess.CalledProcessError as exc:
            stderr = exc.stderr.strip()
            raise RuntimeError(stderr or access_error_message) from exc

        return json.loads(completed.stdout or "[]")


class OmniFocusReader:
    def __init__(self, *, script_path: Path | None = None) -> None:
        self.script_path = script_path or OMNIFOCUS_SCRIPT

    def read_tasks(self) -> list[OmniFocusTaskRecord]:
        if not self.script_path.exists():
            raise RuntimeError("Скрипт экспорта OmniFocus не найден.")

        try:
            completed = subprocess.run(
                ["osascript", "-l", "JavaScript", str(self.script_path)],
                capture_output=True,
                text=True,
                check=True,
            )
        except FileNotFoundError as exc:
            raise RuntimeError("Команда osascript недоступна. Эта интеграция работает только на macOS.") from exc
        except subprocess.CalledProcessError as exc:
            stderr = exc.stderr.strip()
            raise RuntimeError(stderr or "Не удалось получить доступ к OmniFocus. Проверь разрешения macOS.") from exc

        payload = json.loads(completed.stdout or "[]")
        return [
            OmniFocusTaskRecord(
                external_id=item["external_id"],
                folder=item.get("folder", "") or "",
                project=item.get("project", "") or "",
                title=item["title"],
                note=item.get("note", "") or "",
                status=item.get("status", "available") or "available",
                due_date=item.get("due_date"),
                defer_date=item.get("defer_date"),
                flagged=bool(item.get("flagged", False)),
            )
            for item in payload
        ]


class KnowledgeService:
    def __init__(
        self,
        *,
        apple_notes_reader: AppleNotesReader | None = None,
        omnifocus_reader: OmniFocusReader | None = None,
    ) -> None:
        self.apple_notes_reader = apple_notes_reader or AppleNotesReader()
        self.omnifocus_reader = omnifocus_reader or OmniFocusReader()

    def list_documents(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        limit: int = 50,
    ) -> list[Document]:
        stmt: Select[tuple[Document]] = (
            select(Document)
            .where(Document.user_id == user_id, Document.workspace == workspace)
            .order_by(Document.updated_at.desc())
            .limit(limit)
        )
        return list(db.scalars(stmt).all())

    def list_ingestion_runs(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        limit: int = 10,
    ) -> list[IngestionRun]:
        stmt: Select[tuple[IngestionRun]] = (
            select(IngestionRun)
            .where(IngestionRun.user_id == user_id, IngestionRun.workspace == workspace)
            .order_by(IngestionRun.started_at.desc())
            .limit(limit)
        )
        return list(db.scalars(stmt).all())

    def search_chunks(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        query: str,
        limit: int = 5,
    ) -> list[RetrievedKnowledgeChunk]:
        tokens = self._tokenize(query)
        if not tokens:
            return []

        stmt = (
            select(DocumentChunk, Document)
            .join(Document, Document.id == DocumentChunk.document_id)
            .where(
                DocumentChunk.user_id == user_id,
                DocumentChunk.workspace == workspace,
            )
        )

        scored: list[RetrievedKnowledgeChunk] = []
        for chunk, document in db.execute(stmt).all():
            score = self._score_chunk(
                query=query,
                tokens=tokens,
                title=document.title,
                content=chunk.content,
            )
            if score <= 0:
                continue
            scored.append(
                RetrievedKnowledgeChunk(
                    document_id=document.id,
                    title=document.title,
                    source=document.source,
                    source_path=document.source_path,
                    chunk_index=chunk.chunk_index,
                    content=chunk.content,
                    score=score,
                )
            )

        scored.sort(key=lambda item: (item.score, item.title.lower(), item.chunk_index), reverse=True)
        return scored[:limit]

    def ingest_apple_notes(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
    ) -> IngestionSummary:
        return self._ingest_records(
            db,
            user_id=user_id,
            workspace=workspace,
            source=KnowledgeSource.APPLE_NOTES,
            root_path="Apple Notes",
            load_records=self.apple_notes_reader.read_notes,
        )

    def ingest_omnifocus(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
    ) -> IngestionSummary:
        return self._ingest_records(
            db,
            user_id=user_id,
            workspace=workspace,
            source=KnowledgeSource.OMNIFOCUS,
            root_path="OmniFocus",
            load_records=self.omnifocus_reader.read_tasks,
        )

    def sync_sources(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
    ) -> SyncSummary:
        runs: list[IngestionRun] = []
        documents: list[Document] = []

        for source, ingest in (
            (KnowledgeSource.APPLE_NOTES, self.ingest_apple_notes),
            (KnowledgeSource.OMNIFOCUS, self.ingest_omnifocus),
        ):
            try:
                summary = ingest(db, user_id=user_id, workspace=workspace)
            except RuntimeError:
                failed_run = db.scalar(
                    select(IngestionRun)
                    .where(
                        IngestionRun.user_id == user_id,
                        IngestionRun.workspace == workspace,
                        IngestionRun.source == source,
                    )
                    .order_by(IngestionRun.started_at.desc())
                    .limit(1)
                )
                if failed_run is None:
                    raise
                runs.append(failed_run)
                continue

            runs.append(summary.run)
            documents.extend(summary.documents)

        return SyncSummary(runs=runs, documents=documents)

    def ingest_local_notes(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        root_path: str,
    ) -> IngestionSummary:
        root = Path(root_path).expanduser()
        if not root.exists():
            raise ValueError("Указанная папка или файл не существует.")

        files = self._discover_files(root)
        return self._ingest_records(
            db,
            user_id=user_id,
            workspace=workspace,
            source=KnowledgeSource.LOCAL_NOTES,
            root_path=str(root.resolve()),
            load_records=lambda: [
                AppleNoteRecord(
                    external_id=str(note_path.resolve()),
                    account="local",
                    folder=str(note_path.parent.resolve()),
                    title=self._extract_title(note_path, content),
                    content=content,
                )
                for note_path in files
                for content in [note_path.read_text(encoding="utf-8")]
            ],
        )

    def _discover_files(self, root: Path) -> list[Path]:
        if root.is_file():
            return [root] if root.suffix.lower() in SUPPORTED_NOTE_SUFFIXES else []

        return sorted(
            path
            for path in root.rglob("*")
            if path.is_file() and path.suffix.lower() in SUPPORTED_NOTE_SUFFIXES
        )

    def _ingest_records(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        source: KnowledgeSource,
        root_path: str,
        load_records: Callable[[], list[KnowledgeRecord]],
    ) -> IngestionSummary:
        run = IngestionRun(
            id=str(uuid4()),
            user_id=user_id,
            workspace=workspace,
            source=source,
            root_path=root_path,
            status=IngestionStatus.RUNNING,
            discovered_count=0,
            indexed_count=0,
        )
        db.add(run)
        db.commit()
        db.refresh(run)

        indexed_documents: list[Document] = []
        try:
            records = load_records()
            run.discovered_count = len(records)
            db.add(run)
            db.commit()
            db.refresh(run)

            current_document_ids: set[str] = set()
            for record in records:
                document = self._upsert_document(
                    db,
                    user_id=user_id,
                    workspace=workspace,
                    source=source,
                    source_path=record.source_path,
                    title=record.title,
                    content=record.content,
                    stable_key=record.external_id,
                )
                indexed_documents.append(document)
                current_document_ids.add(document.id)

            self._prune_source_documents(
                db,
                user_id=user_id,
                workspace=workspace,
                source=source,
                keep_ids=current_document_ids,
            )

            run.status = IngestionStatus.COMPLETED
            run.indexed_count = len(indexed_documents)
            run.finished_at = utcnow()
            db.add(run)
            db.commit()
            db.refresh(run)
        except Exception as exc:
            db.rollback()
            run = db.get(IngestionRun, run.id) or run
            run.status = IngestionStatus.FAILED
            run.indexed_count = len(indexed_documents)
            run.error_message = str(exc)
            run.finished_at = utcnow()
            db.add(run)
            db.commit()
            db.refresh(run)
            raise

        return IngestionSummary(run=run, documents=indexed_documents)

    def _upsert_document(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        source: KnowledgeSource,
        source_path: str,
        title: str,
        content: str,
        stable_key: str,
    ) -> Document:
        checksum = hashlib.sha256(content.encode("utf-8")).hexdigest()
        chunks = self._split_into_chunks(content)
        document_id = self._make_document_id(
            user_id=user_id,
            workspace=workspace,
            source=source,
            stable_key=stable_key,
        )
        existing = db.get(Document, document_id)

        if existing is None:
            document = Document(
                id=document_id,
                user_id=user_id,
                workspace=workspace,
                source=source,
                source_path=source_path,
                title=title[:255],
                content=content,
                checksum=checksum,
                content_length=len(content),
                chunk_count=len(chunks),
                last_ingested_at=utcnow(),
            )
            db.add(document)
            db.flush()
        else:
            document = existing
            document.source_path = source_path
            document.title = title[:255]
            document.content = content
            document.checksum = checksum
            document.content_length = len(content)
            document.chunk_count = len(chunks)
            document.last_ingested_at = utcnow()
            db.add(document)
            db.flush()
            db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document.id))

        for index, chunk in enumerate(chunks):
            db.add(
                DocumentChunk(
                    document_id=document.id,
                    user_id=user_id,
                    workspace=workspace,
                    chunk_index=index,
                    content=chunk,
                    content_length=len(chunk),
                )
            )

        db.commit()
        db.refresh(document)
        return document

    def _prune_source_documents(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        source: KnowledgeSource,
        keep_ids: set[str],
    ) -> None:
        stmt = select(Document.id).where(
            Document.user_id == user_id,
            Document.workspace == workspace,
            Document.source == source,
        )
        existing_ids = set(db.scalars(stmt).all())
        stale_ids = existing_ids - keep_ids
        if not stale_ids:
            return

        db.execute(delete(Document).where(Document.id.in_(stale_ids)))
        db.commit()

    def _make_document_id(
        self,
        *,
        user_id: str,
        workspace: str,
        source: KnowledgeSource,
        stable_key: str,
    ) -> str:
        raw = f"{user_id}:{workspace}:{source.value}:{stable_key}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _extract_title(self, note_path: Path, content: str) -> str:
        for line in content.splitlines():
            cleaned = line.strip().lstrip("#").strip()
            if cleaned:
                return cleaned[:255]
        return note_path.stem[:255]

    def _split_into_chunks(self, content: str, *, max_chars: int = 1200) -> list[str]:
        paragraphs = [part.strip() for part in content.split("\n\n") if part.strip()]
        if not paragraphs:
            return [content.strip()] if content.strip() else [""]

        chunks: list[str] = []
        current = ""
        for paragraph in paragraphs:
            candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
            if len(candidate) <= max_chars:
                current = candidate
                continue
            if current:
                chunks.append(current)
            if len(paragraph) <= max_chars:
                current = paragraph
                continue
            start = 0
            while start < len(paragraph):
                end = start + max_chars
                chunks.append(paragraph[start:end].strip())
                start = end
            current = ""
        if current:
            chunks.append(current)
        return chunks or [content[:max_chars]]

    def _tokenize(self, value: str) -> set[str]:
        return {token for token in re.findall(r"[A-Za-zА-Яа-я0-9_'-]{3,}", value.lower())}

    def _score_chunk(
        self,
        *,
        query: str,
        tokens: set[str],
        title: str,
        content: str,
    ) -> int:
        haystack = f"{title}\n{content}".lower()
        score = 0
        for token in tokens:
            if token in haystack:
                score += 3
            if token in title.lower():
                score += 2
            if len(token) >= 4 and token[:4] in haystack:
                score += 1

        normalized_query = " ".join(query.lower().split())
        if normalized_query and normalized_query in haystack:
            score += 5

        return score
