from pydantic import BaseModel


class HistoryEventRead(BaseModel):
    run_id: str
    actor_id: str
    workspace: str
    summary: str
    event_type: str
    created_at: str
    details: dict


class HistoryListResponse(BaseModel):
    items: list[HistoryEventRead]


class HistoryRunResponse(BaseModel):
    run_id: str
    events: list[HistoryEventRead]
