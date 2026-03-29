from dataclasses import asdict

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from apps.api.schemas.dashboard import DashboardResponse
from core.db import get_db
from services import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def get_dashboard_service() -> DashboardService:
    return DashboardService()


@router.get("", response_model=DashboardResponse)
def get_dashboard(
    user_id: str = Query(...),
    workspace: str = Query(...),
    db: Session = Depends(get_db),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
) -> DashboardResponse:
    overview = dashboard_service.build_overview(db, user_id=user_id, workspace=workspace)
    return DashboardResponse(**asdict(overview))
