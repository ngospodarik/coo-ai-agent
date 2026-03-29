import json
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from sqlalchemy import Select, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from core.config import settings
from core.models.memory_item import MemoryItem, MemoryKind, MemorySensitivity


@dataclass(slots=True)
class LocalMemoryRecord:
    id: str
    user_id: str
    workspace: str
    kind: MemoryKind
    source: str
    summary: str
    content: str
    sensitivity: MemorySensitivity
    is_pinned: bool
    confidence: float


class MemoryService:
    def __init__(self, *, local_memory_path: str | None = None) -> None:
        self.local_memory_path = Path(local_memory_path or settings.local_memory_path)

    def list_items(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        limit: int = 20,
    ) -> list[MemoryItem]:
        stmt: Select[tuple[MemoryItem]] = (
            select(MemoryItem)
            .where(MemoryItem.user_id == user_id, MemoryItem.workspace == workspace)
            .order_by(MemoryItem.is_pinned.desc(), MemoryItem.updated_at.desc())
            .limit(limit)
        )
        return list(db.scalars(stmt).all())

    def list_items_with_fallback(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        limit: int = 20,
    ) -> list[MemoryItem | LocalMemoryRecord]:
        try:
            return self.list_items(db, user_id=user_id, workspace=workspace, limit=limit)
        except SQLAlchemyError:
            db.rollback()
            return self._list_local_items(user_id=user_id, workspace=workspace, limit=limit)

    def create_item(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        kind: MemoryKind,
        source: str,
        content: str,
        summary: str,
        sensitivity: MemorySensitivity,
        is_pinned: bool,
        confidence: float,
    ) -> MemoryItem:
        item = MemoryItem(
            id=str(uuid4()),
            user_id=user_id,
            workspace=workspace,
            kind=kind,
            source=source,
            content=content,
            summary=summary,
            sensitivity=sensitivity,
            is_pinned=is_pinned,
            confidence=confidence,
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    def create_item_with_fallback(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        kind: MemoryKind,
        source: str,
        content: str,
        summary: str,
        sensitivity: MemorySensitivity,
        is_pinned: bool,
        confidence: float,
    ) -> MemoryItem | LocalMemoryRecord:
        try:
            return self.create_item(
                db,
                user_id=user_id,
                workspace=workspace,
                kind=kind,
                source=source,
                content=content,
                summary=summary,
                sensitivity=sensitivity,
                is_pinned=is_pinned,
                confidence=confidence,
            )
        except SQLAlchemyError:
            db.rollback()
            return self._create_local_item(
                user_id=user_id,
                workspace=workspace,
                kind=kind,
                source=source,
                content=content,
                summary=summary,
                sensitivity=sensitivity,
                is_pinned=is_pinned,
                confidence=confidence,
            )

    def delete_item(self, db: Session, *, item_id: str) -> bool:
        item = db.get(MemoryItem, item_id)
        if item is None:
            return False

        db.delete(item)
        db.commit()
        return True

    def delete_item_with_fallback(self, db: Session, *, item_id: str) -> bool:
        try:
            return self.delete_item(db, item_id=item_id)
        except SQLAlchemyError:
            db.rollback()
            return self._delete_local_item(item_id=item_id)

    def get_context_snippets(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        kind: MemoryKind | None = None,
        limit: int = 5,
    ) -> list[str]:
        stmt = select(MemoryItem).where(
            MemoryItem.user_id == user_id,
            MemoryItem.workspace == workspace,
        )
        if kind is not None:
            stmt = stmt.where(MemoryItem.kind == kind)

        stmt = stmt.order_by(MemoryItem.is_pinned.desc(), MemoryItem.updated_at.desc()).limit(limit)
        items = list(db.scalars(stmt).all())

        for item in items:
            item.access_count += 1
            db.add(item)
        if items:
            db.commit()

        return [item.summary for item in items]

    def get_context_snippets_with_fallback(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        kind: MemoryKind | None = None,
        limit: int = 5,
    ) -> list[str]:
        try:
            return self.get_context_snippets(
                db,
                user_id=user_id,
                workspace=workspace,
                kind=kind,
                limit=limit,
            )
        except SQLAlchemyError:
            db.rollback()
            items = self._list_local_items(user_id=user_id, workspace=workspace, limit=limit, kind=kind)
            return [item.summary for item in items]

    def _read_local_payload(self) -> list[dict]:
        if not self.local_memory_path.exists():
            return []
        return json.loads(self.local_memory_path.read_text(encoding="utf-8"))

    def _write_local_payload(self, payload: list[dict]) -> None:
        self.local_memory_path.parent.mkdir(parents=True, exist_ok=True)
        self.local_memory_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _serialize_local_item(self, item: LocalMemoryRecord) -> dict:
        return {
            "id": item.id,
            "user_id": item.user_id,
            "workspace": item.workspace,
            "kind": item.kind.value,
            "source": item.source,
            "summary": item.summary,
            "content": item.content,
            "sensitivity": item.sensitivity.value,
            "is_pinned": item.is_pinned,
            "confidence": item.confidence,
        }

    def _deserialize_local_item(self, payload: dict) -> LocalMemoryRecord:
        return LocalMemoryRecord(
            id=payload["id"],
            user_id=payload["user_id"],
            workspace=payload["workspace"],
            kind=MemoryKind(payload["kind"]),
            source=payload["source"],
            summary=payload["summary"],
            content=payload["content"],
            sensitivity=MemorySensitivity(payload["sensitivity"]),
            is_pinned=payload["is_pinned"],
            confidence=float(payload["confidence"]),
        )

    def _list_local_items(
        self,
        *,
        user_id: str,
        workspace: str,
        limit: int,
        kind: MemoryKind | None = None,
    ) -> list[LocalMemoryRecord]:
        items = [
            self._deserialize_local_item(item)
            for item in self._read_local_payload()
            if item["user_id"] == user_id and item["workspace"] == workspace
        ]
        if kind is not None:
            items = [item for item in items if item.kind == kind]
        items.sort(key=lambda item: (not item.is_pinned, item.summary.lower()))
        return items[:limit]

    def _create_local_item(
        self,
        *,
        user_id: str,
        workspace: str,
        kind: MemoryKind,
        source: str,
        content: str,
        summary: str,
        sensitivity: MemorySensitivity,
        is_pinned: bool,
        confidence: float,
    ) -> LocalMemoryRecord:
        item = LocalMemoryRecord(
            id=str(uuid4()),
            user_id=user_id,
            workspace=workspace,
            kind=kind,
            source=source,
            summary=summary,
            content=content,
            sensitivity=sensitivity,
            is_pinned=is_pinned,
            confidence=confidence,
        )
        payload = self._read_local_payload()
        payload.append(self._serialize_local_item(item))
        self._write_local_payload(payload)
        return item

    def _delete_local_item(self, *, item_id: str) -> bool:
        payload = self._read_local_payload()
        new_payload = [item for item in payload if item["id"] != item_id]
        if len(new_payload) == len(payload):
            return False
        self._write_local_payload(new_payload)
        return True
