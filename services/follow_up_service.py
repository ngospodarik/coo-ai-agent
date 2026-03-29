import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from sqlalchemy import Select, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from core.config import settings
from core.models.common import utcnow
from core.models.follow_up import FollowUp, FollowUpPriority, FollowUpSource, FollowUpStatus


@dataclass(slots=True)
class LocalFollowUpRecord:
    id: str
    user_id: str
    workspace: str
    title: str
    details: str
    status: FollowUpStatus
    priority: FollowUpPriority
    source: FollowUpSource
    source_run_id: str | None
    source_label: str | None
    completed_at: str | None
    created_at: str
    updated_at: str


class FollowUpService:
    def __init__(self, *, local_follow_ups_path: str | None = None) -> None:
        self.local_follow_ups_path = Path(local_follow_ups_path or settings.local_follow_ups_path)

    def list_items(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        include_done: bool = False,
        limit: int = 30,
    ) -> list[FollowUp]:
        stmt: Select[tuple[FollowUp]] = (
            select(FollowUp)
            .where(FollowUp.user_id == user_id, FollowUp.workspace == workspace)
            .order_by(FollowUp.updated_at.desc())
            .limit(limit)
        )
        if not include_done:
            stmt = stmt.where(FollowUp.status != FollowUpStatus.DONE)
        return list(db.scalars(stmt).all())

    def list_items_with_fallback(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        include_done: bool = False,
        limit: int = 30,
    ) -> list[FollowUp | LocalFollowUpRecord]:
        try:
            return self.list_items(
                db,
                user_id=user_id,
                workspace=workspace,
                include_done=include_done,
                limit=limit,
            )
        except SQLAlchemyError:
            db.rollback()
            return self._list_local_items(
                user_id=user_id,
                workspace=workspace,
                include_done=include_done,
                limit=limit,
            )

    def create_item(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        title: str,
        details: str,
        priority: FollowUpPriority,
        source: FollowUpSource,
        source_run_id: str | None = None,
        source_label: str | None = None,
    ) -> FollowUp:
        item = FollowUp(
            id=str(uuid4()),
            user_id=user_id,
            workspace=workspace,
            title=title,
            details=details,
            priority=priority,
            source=source,
            source_run_id=source_run_id,
            source_label=source_label,
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    def create_items_with_fallback(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
        items: list[dict],
    ) -> list[FollowUp | LocalFollowUpRecord]:
        created: list[FollowUp | LocalFollowUpRecord] = []
        for index, item in enumerate(items):
            try:
                created_item = self.create_item(
                    db,
                    user_id=user_id,
                    workspace=workspace,
                    title=item["title"],
                    details=item.get("details", ""),
                    priority=item.get("priority", FollowUpPriority.NORMAL),
                    source=item.get("source", FollowUpSource.MANUAL),
                    source_run_id=item.get("source_run_id"),
                    source_label=item.get("source_label"),
                )
            except SQLAlchemyError:
                db.rollback()
                created.extend(
                    self._create_local_items(
                        user_id=user_id,
                        workspace=workspace,
                        items=items[index:],
                    )
                )
                break
            else:
                created.append(created_item)
        return created

    def update_status(
        self,
        db: Session,
        *,
        item_id: str,
        status: FollowUpStatus,
    ) -> FollowUp | None:
        item = db.get(FollowUp, item_id)
        if item is None:
            return None
        item.status = status
        item.completed_at = utcnow() if status == FollowUpStatus.DONE else None
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    def update_status_with_fallback(
        self,
        db: Session,
        *,
        item_id: str,
        status: FollowUpStatus,
    ) -> FollowUp | LocalFollowUpRecord | None:
        try:
            return self.update_status(db, item_id=item_id, status=status)
        except SQLAlchemyError:
            db.rollback()
            return self._update_local_status(item_id=item_id, status=status)

    def build_daily_brief_items(
        self,
        *,
        date: str,
        run_id: str,
        suggestions: list[str],
    ) -> list[dict]:
        return [
            {
                "title": suggestion,
                "details": f"Создано из ежедневного брифа за {date}.",
                "priority": FollowUpPriority.NORMAL,
                "source": FollowUpSource.DAILY_BRIEF,
                "source_run_id": run_id,
                "source_label": f"Ежедневный бриф {date}",
            }
            for suggestion in suggestions
            if suggestion.strip() and not suggestion.strip().lower().startswith("no follow-ups")
        ]

    def build_meeting_prep_items(
        self,
        *,
        title: str,
        attendee: str,
        run_id: str,
        suggestions: list[str],
    ) -> list[dict]:
        return [
            {
                "title": f"Обсудить: {suggestion}",
                "details": f"Создано из подготовки ко встрече «{title}» с участником {attendee}.",
                "priority": FollowUpPriority.HIGH,
                "source": FollowUpSource.MEETING_PREP,
                "source_run_id": run_id,
                "source_label": f"Подготовка ко встрече {title}",
            }
            for suggestion in suggestions
            if suggestion.strip()
        ]

    def _read_local_payload(self) -> list[dict]:
        if not self.local_follow_ups_path.exists():
            return []
        return json.loads(self.local_follow_ups_path.read_text(encoding="utf-8"))

    def _write_local_payload(self, payload: list[dict]) -> None:
        self.local_follow_ups_path.parent.mkdir(parents=True, exist_ok=True)
        self.local_follow_ups_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _serialize_local_item(self, item: LocalFollowUpRecord) -> dict:
        return {
            "id": item.id,
            "user_id": item.user_id,
            "workspace": item.workspace,
            "title": item.title,
            "details": item.details,
            "status": item.status.value,
            "priority": item.priority.value,
            "source": item.source.value,
            "source_run_id": item.source_run_id,
            "source_label": item.source_label,
            "completed_at": item.completed_at,
            "created_at": item.created_at,
            "updated_at": item.updated_at,
        }

    def _deserialize_local_item(self, payload: dict) -> LocalFollowUpRecord:
        return LocalFollowUpRecord(
            id=payload["id"],
            user_id=payload["user_id"],
            workspace=payload["workspace"],
            title=payload["title"],
            details=payload.get("details", ""),
            status=FollowUpStatus(payload["status"]),
            priority=FollowUpPriority(payload["priority"]),
            source=FollowUpSource(payload["source"]),
            source_run_id=payload.get("source_run_id"),
            source_label=payload.get("source_label"),
            completed_at=payload.get("completed_at"),
            created_at=payload["created_at"],
            updated_at=payload["updated_at"],
        )

    def _list_local_items(
        self,
        *,
        user_id: str,
        workspace: str,
        include_done: bool,
        limit: int,
    ) -> list[LocalFollowUpRecord]:
        items = [
            self._deserialize_local_item(item)
            for item in self._read_local_payload()
            if item["user_id"] == user_id and item["workspace"] == workspace
        ]
        if not include_done:
            items = [item for item in items if item.status != FollowUpStatus.DONE]
        items.sort(key=lambda item: item.updated_at, reverse=True)
        return items[:limit]

    def _create_local_items(
        self,
        *,
        user_id: str,
        workspace: str,
        items: list[dict],
    ) -> list[LocalFollowUpRecord]:
        payload = self._read_local_payload()
        created: list[LocalFollowUpRecord] = []
        for item in items:
            now = datetime.now().isoformat()
            record = LocalFollowUpRecord(
                id=str(uuid4()),
                user_id=user_id,
                workspace=workspace,
                title=item["title"],
                details=item.get("details", ""),
                status=FollowUpStatus.NEW,
                priority=item.get("priority", FollowUpPriority.NORMAL),
                source=item.get("source", FollowUpSource.MANUAL),
                source_run_id=item.get("source_run_id"),
                source_label=item.get("source_label"),
                completed_at=None,
                created_at=now,
                updated_at=now,
            )
            payload.append(self._serialize_local_item(record))
            created.append(record)
        self._write_local_payload(payload)
        return created

    def _update_local_status(
        self,
        *,
        item_id: str,
        status: FollowUpStatus,
    ) -> LocalFollowUpRecord | None:
        payload = self._read_local_payload()
        updated: LocalFollowUpRecord | None = None
        for item in payload:
            if item["id"] != item_id:
                continue
            now = datetime.now().isoformat()
            item["status"] = status.value
            item["completed_at"] = now if status == FollowUpStatus.DONE else None
            item["updated_at"] = now
            updated = self._deserialize_local_item(item)
            break
        if updated is None:
            return None
        self._write_local_payload(payload)
        return updated
