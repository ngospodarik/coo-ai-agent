from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from apps.api.schemas.follow_up import FollowUpListResponse, FollowUpRead, FollowUpStatusUpdateRequest
from core.audit import try_record_audit_event
from core.db import get_db
from core.models.audit_event import AuditEventType
from services import FollowUpService

router = APIRouter(prefix="/follow-ups", tags=["follow-ups"])


def get_follow_up_service() -> FollowUpService:
    return FollowUpService()


@router.get("", response_model=FollowUpListResponse)
def list_follow_ups(
    user_id: str = Query(..., min_length=1),
    workspace: str = Query(..., min_length=1),
    include_done: bool = Query(False),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    follow_up_service: FollowUpService = Depends(get_follow_up_service),
) -> FollowUpListResponse:
    items = follow_up_service.list_items_with_fallback(
        db,
        user_id=user_id,
        workspace=workspace,
        include_done=include_done,
        limit=limit,
    )
    return FollowUpListResponse(items=[FollowUpRead.model_validate(item, from_attributes=True) for item in items])


@router.patch("/{item_id}", response_model=FollowUpRead)
def update_follow_up_status(
    item_id: str,
    request: FollowUpStatusUpdateRequest,
    db: Session = Depends(get_db),
    follow_up_service: FollowUpService = Depends(get_follow_up_service),
) -> FollowUpRead:
    existing_items = follow_up_service.list_items_with_fallback(
        db,
        user_id=request.user_id,
        workspace=request.workspace,
        include_done=True,
        limit=200,
    )
    if not any(item.id == item_id for item in existing_items):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Такой follow-up не найден.")

    updated = follow_up_service.update_status_with_fallback(
        db,
        item_id=item_id,
        status=request.status,
    )
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Такой follow-up не найден.")

    try_record_audit_event(
        db,
        actor_id=request.user_id,
        workspace=request.workspace,
        event_type=AuditEventType.FOLLOW_UP_UPDATE,
        summary="Follow-up status updated.",
        details={"follow_up_id": item_id, "status": request.status.value},
    )

    return FollowUpRead.model_validate(updated, from_attributes=True)
