from dataclasses import dataclass

from sqlalchemy.orm import Session

from core.models.follow_up import FollowUpStatus
from core.models.memory_item import MemoryKind
from services.follow_up_service import FollowUpService
from services.history_service import HistoryService
from services.knowledge_service import KnowledgeService
from services.memory_service import MemoryService


@dataclass(slots=True)
class DashboardOverview:
    workspace: str
    user_id: str
    pinned_memory_count: int
    recent_runs_count: int
    open_follow_ups_count: int
    knowledge_documents_count: int
    knowledge_last_sync_at: str | None
    profile_memory: list[str]
    project_memory: list[str]
    recent_run_summaries: list[str]
    follow_up_titles: list[str]
    quick_actions: list[str]


class DashboardService:
    def __init__(
        self,
        *,
        memory_service: MemoryService | None = None,
        history_service: HistoryService | None = None,
        follow_up_service: FollowUpService | None = None,
        knowledge_service: KnowledgeService | None = None,
    ) -> None:
        self.memory_service = memory_service or MemoryService()
        self.history_service = history_service or HistoryService()
        self.follow_up_service = follow_up_service or FollowUpService()
        self.knowledge_service = knowledge_service or KnowledgeService()

    def build_overview(
        self,
        db: Session,
        *,
        user_id: str,
        workspace: str,
    ) -> DashboardOverview:
        memory_items = self.memory_service.list_items_with_fallback(
            db,
            user_id=user_id,
            workspace=workspace,
            limit=50,
        )
        recent_runs = self.history_service.list_recent_runs_safe(
            db,
            actor_id=user_id,
            workspace=workspace,
            limit=5,
        )
        follow_ups = self.follow_up_service.list_items_with_fallback(
            db,
            user_id=user_id,
            workspace=workspace,
            include_done=False,
            limit=10,
        )
        documents = self.knowledge_service.list_documents(
            db,
            user_id=user_id,
            workspace=workspace,
            limit=200,
        )
        ingestion_runs = self.knowledge_service.list_ingestion_runs(
            db,
            user_id=user_id,
            workspace=workspace,
            limit=10,
        )

        profile_memory = [
            item.summary for item in memory_items if item.kind == MemoryKind.PROFILE
        ][:3]
        project_memory = [
            item.summary for item in memory_items if item.kind == MemoryKind.PROJECT
        ][:3]
        recent_run_summaries = [item.summary for item in recent_runs][:5]
        follow_up_titles = [item.title for item in follow_ups][:5]
        pinned_memory_count = sum(1 for item in memory_items if item.is_pinned)
        recent_runs_count = len(recent_runs)
        open_follow_ups_count = sum(1 for item in follow_ups if item.status != FollowUpStatus.DONE)
        knowledge_documents_count = len(documents)
        last_sync = next(
            (item.finished_at.isoformat() for item in ingestion_runs if item.finished_at is not None),
            None,
        )

        quick_actions: list[str] = []
        if open_follow_ups_count:
            quick_actions.append(f"Разбери follow-up inbox: {open_follow_ups_count} активных пункта.")
        if not knowledge_documents_count:
            quick_actions.append("Синхронизируй Notes и OmniFocus, чтобы ассистент видел реальный контекст из записей и задач.")
        if not profile_memory:
            quick_actions.append("Сохрани 1-2 личные предпочтения в память ассистента.")
        if not project_memory:
            quick_actions.append("Добавь проектный контекст, чтобы подготовка ко встречам стала точнее.")
        if not recent_run_summaries:
            quick_actions.append("Запусти ежедневный бриф, чтобы появилась первая история использования.")
        if not quick_actions:
            quick_actions.append("Обнови ежедневный бриф и проверь, не пора ли подготовиться к следующей встрече.")

        return DashboardOverview(
            workspace=workspace,
            user_id=user_id,
            pinned_memory_count=pinned_memory_count,
            recent_runs_count=recent_runs_count,
            open_follow_ups_count=open_follow_ups_count,
            knowledge_documents_count=knowledge_documents_count,
            knowledge_last_sync_at=last_sync,
            profile_memory=profile_memory,
            project_memory=project_memory,
            recent_run_summaries=recent_run_summaries,
            follow_up_titles=follow_up_titles,
            quick_actions=quick_actions,
        )
