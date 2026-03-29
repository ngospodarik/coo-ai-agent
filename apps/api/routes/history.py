from dataclasses import asdict

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from apps.api.schemas.history import HistoryEventRead, HistoryListResponse, HistoryRunResponse
from core.db import get_db
from services import HistoryService

router = APIRouter(prefix="/history", tags=["history"])


def get_history_service() -> HistoryService:
    return HistoryService()


@router.get("", response_model=HistoryListResponse)
def list_history(
    user_id: str = Query(...),
    workspace: str = Query(...),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    history_service: HistoryService = Depends(get_history_service),
) -> HistoryListResponse:
    items = history_service.list_recent_runs_safe(
        db,
        actor_id=user_id,
        workspace=workspace,
        limit=limit,
    )
    return HistoryListResponse(items=[HistoryEventRead(**asdict(item)) for item in items])


@router.get("/{run_id}", response_model=HistoryRunResponse)
def get_history_run(
    run_id: str,
    db: Session = Depends(get_db),
    history_service: HistoryService = Depends(get_history_service),
) -> HistoryRunResponse:
    details = history_service.get_run_details_safe(db, run_id=run_id)
    return HistoryRunResponse(
        run_id=details.run_id,
        events=[HistoryEventRead(**asdict(item)) for item in details.events],
    )
