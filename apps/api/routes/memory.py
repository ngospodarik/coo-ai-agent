from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from apps.api.schemas.memory import (
    MemoryDeleteRequest,
    MemoryItemCreateRequest,
    MemoryItemRead,
    MemoryListResponse,
)
from core.audit import try_record_audit_event
from core.db import get_db
from core.models.audit_event import AuditEventType
from core.models.memory_item import MemoryKind, MemorySensitivity
from services import MemoryService

router = APIRouter(prefix="/memory", tags=["memory"])


def get_memory_service() -> MemoryService:
    return MemoryService()


def _serialize_item(item) -> MemoryItemRead:
    return MemoryItemRead(
        id=item.id,
        user_id=item.user_id,
        workspace=item.workspace,
        kind=item.kind.value,
        source=item.source,
        summary=item.summary,
        content=item.content,
        sensitivity=item.sensitivity.value,
        is_pinned=item.is_pinned,
        confidence=item.confidence,
    )


@router.get("", response_model=MemoryListResponse)
def list_memory_items(
    user_id: str = Query(...),
    workspace: str = Query(...),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    memory_service: MemoryService = Depends(get_memory_service),
) -> MemoryListResponse:
    items = memory_service.list_items_with_fallback(
        db,
        user_id=user_id,
        workspace=workspace,
        limit=limit,
    )

    return MemoryListResponse(items=[_serialize_item(item) for item in items])


@router.post("", response_model=MemoryItemRead, status_code=status.HTTP_201_CREATED)
def create_memory_item(
    request: MemoryItemCreateRequest,
    db: Session = Depends(get_db),
    memory_service: MemoryService = Depends(get_memory_service),
) -> MemoryItemRead:
    try:
        item = memory_service.create_item_with_fallback(
            db,
            user_id=request.user_id,
            workspace=request.workspace,
            kind=MemoryKind(request.kind),
            source=request.source,
            content=request.content,
            summary=request.summary,
            sensitivity=MemorySensitivity(request.sensitivity),
            is_pinned=request.is_pinned,
            confidence=request.confidence,
        )
    except ValueError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Некорректный тип памяти или уровень чувствительности.",
        ) from exc

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.MEMORY_WRITE,
        summary="Memory item saved.",
        details={
            "memory_id": item.id,
            "kind": item.kind.value,
            "source": item.source,
            "summary": item.summary,
        },
    )

    return _serialize_item(item)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_memory_item(
    item_id: str,
    request: MemoryDeleteRequest,
    db: Session = Depends(get_db),
    memory_service: MemoryService = Depends(get_memory_service),
) -> None:
    existing_items = memory_service.list_items_with_fallback(
        db,
        user_id=request.user_id,
        workspace=request.workspace,
        limit=100,
    )
    deleted_item = next((item for item in existing_items if item.id == item_id), None)
    deleted = memory_service.delete_item_with_fallback(db, item_id=item_id)

    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Элемент памяти не найден.")

    if deleted_item is not None:
        try_record_audit_event(
            db,
            actor_id=deleted_item.user_id,
            workspace=deleted_item.workspace,
            event_type=AuditEventType.MEMORY_DELETE,
            summary="Memory item deleted.",
            details={
                "memory_id": deleted_item.id,
                "kind": deleted_item.kind.value,
                "summary": deleted_item.summary,
            },
        )
