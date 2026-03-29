import json
from pathlib import Path
from typing import Any

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from core.config import settings
from core.models.audit_event import AuditEvent, AuditEventType
from core.models.common import utcnow


def _read_local_history() -> list[dict[str, Any]]:
    path = Path(settings.local_history_path)
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def _write_local_history(payload: list[dict[str, Any]]) -> None:
    path = Path(settings.local_history_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def record_audit_event(
    db: Session,
    *,
    actor_id: str,
    workspace: str,
    event_type: AuditEventType,
    summary: str,
    details: dict[str, Any],
    run_id: str | None = None,
) -> AuditEvent:
    event = AuditEvent(
        actor_id=actor_id,
        workspace=workspace,
        event_type=event_type,
        run_id=run_id,
        summary=summary,
        details_json=json.dumps(details, ensure_ascii=True, sort_keys=True),
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def try_record_audit_event(
    db: Session,
    *,
    actor_id: str,
    workspace: str,
    event_type: AuditEventType,
    summary: str,
    details: dict[str, Any],
    run_id: str | None = None,
) -> AuditEvent | None:
    try:
        return record_audit_event(
            db,
            actor_id=actor_id,
            workspace=workspace,
            event_type=event_type,
            summary=summary,
            details=details,
            run_id=run_id,
        )
    except SQLAlchemyError:
        db.rollback()
        payload = _read_local_history()
        payload.append(
            {
                "run_id": run_id or "",
                "actor_id": actor_id,
                "workspace": workspace,
                "event_type": event_type.value,
                "summary": summary,
                "details": details,
                "created_at": utcnow().isoformat(),
            }
        )
        _write_local_history(payload)
        return None
