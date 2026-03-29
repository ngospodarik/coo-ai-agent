from pydantic import BaseModel


class DashboardResponse(BaseModel):
    workspace: str
    user_id: str
    pinned_memory_count: int
    recent_runs_count: int
    open_follow_ups_count: int
    knowledge_documents_count: int
    knowledge_last_sync_at: str | None = None
    profile_memory: list[str]
    project_memory: list[str]
    recent_run_summaries: list[str]
    follow_up_titles: list[str]
    quick_actions: list[str]
