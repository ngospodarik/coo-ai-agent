import json
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from core.config import settings
from core.models.audit_event import AuditEvent, AuditEventType


@dataclass(slots=True)
class RunHistoryItem:
    run_id: str
    actor_id: str
    workspace: str
    summary: str
    event_type: str
    created_at: str
    details: dict


@dataclass(slots=True)
class RunHistoryDetails:
    run_id: str
    events: list[RunHistoryItem]


class HistoryService:
    def __init__(self, *, local_history_path: str | None = None) -> None:
        self.local_history_path = Path(local_history_path or settings.local_history_path)

    def list_recent_runs(
        self,
        db: Session,
        *,
        actor_id: str,
        workspace: str,
        limit: int = 10,
    ) -> list[RunHistoryItem]:
        stmt = (
            select(AuditEvent)
            .where(
                AuditEvent.actor_id == actor_id,
                AuditEvent.workspace == workspace,
                AuditEvent.run_id.is_not(None),
                AuditEvent.event_type == AuditEventType.USER_REQUEST,
            )
            .order_by(AuditEvent.created_at.desc())
            .limit(limit)
        )
        rows = list(db.scalars(stmt).all())
        return [self._serialize_event(row) for row in rows]

    def get_run_details(self, db: Session, *, run_id: str) -> RunHistoryDetails:
        stmt = (
            select(AuditEvent)
            .where(AuditEvent.run_id == run_id)
            .order_by(AuditEvent.created_at.asc())
        )
        rows = list(db.scalars(stmt).all())
        return RunHistoryDetails(run_id=run_id, events=[self._serialize_event(row) for row in rows])

    def list_recent_runs_safe(
        self,
        db: Session,
        *,
        actor_id: str,
        workspace: str,
        limit: int = 10,
    ) -> list[RunHistoryItem]:
        try:
            return self.list_recent_runs(db, actor_id=actor_id, workspace=workspace, limit=limit)
        except SQLAlchemyError:
            db.rollback()
            return self._list_recent_runs_local(actor_id=actor_id, workspace=workspace, limit=limit)

    def get_run_details_safe(self, db: Session, *, run_id: str) -> RunHistoryDetails:
        try:
            return self.get_run_details(db, run_id=run_id)
        except SQLAlchemyError:
            db.rollback()
            return self._get_run_details_local(run_id=run_id)

    def _serialize_event(self, row: AuditEvent) -> RunHistoryItem:
        try:
            details = json.loads(row.details_json)
        except json.JSONDecodeError:
            details = {"raw": row.details_json}

        return RunHistoryItem(
            run_id=row.run_id or "",
            actor_id=row.actor_id,
            workspace=row.workspace,
            summary=row.summary,
            event_type=row.event_type.value,
            created_at=row.created_at.isoformat(),
            details=details,
        )

    def _read_local_history(self) -> list[dict]:
        if not self.local_history_path.exists():
            return []
        return json.loads(self.local_history_path.read_text(encoding="utf-8"))

    def _list_recent_runs_local(
        self,
        *,
        actor_id: str,
        workspace: str,
        limit: int,
    ) -> list[RunHistoryItem]:
        items = [
            RunHistoryItem(
                run_id=item.get("run_id", ""),
                actor_id=item["actor_id"],
                workspace=item["workspace"],
                summary=item["summary"],
                event_type=item["event_type"],
                created_at=item["created_at"],
                details=item.get("details", {}),
            )
            for item in self._read_local_history()
            if item["actor_id"] == actor_id
            and item["workspace"] == workspace
            and item.get("run_id")
            and item["event_type"] == AuditEventType.USER_REQUEST.value
        ]
        items.sort(key=lambda item: item.created_at, reverse=True)
        return items[:limit]

    def _get_run_details_local(self, *, run_id: str) -> RunHistoryDetails:
        items = [
            RunHistoryItem(
                run_id=item.get("run_id", ""),
                actor_id=item["actor_id"],
                workspace=item["workspace"],
                summary=item["summary"],
                event_type=item["event_type"],
                created_at=item["created_at"],
                details=item.get("details", {}),
            )
            for item in self._read_local_history()
            if item.get("run_id") == run_id
        ]
        items.sort(key=lambda item: item.created_at)
        return RunHistoryDetails(run_id=run_id, events=items)
