from fastapi import FastAPI

from apps.api.routes.agent_runs import router as agent_runs_router
from apps.api.routes.approvals import router as approvals_router
from apps.api.routes.dashboard import router as dashboard_router
from apps.api.routes.follow_ups import router as follow_ups_router
from apps.api.routes.health import router as health_router
from apps.api.routes.history import router as history_router
from apps.api.routes.knowledge import router as knowledge_router
from apps.api.routes.memory import router as memory_router
from apps.api.routes.ui import router as ui_router
from core.config import settings
import core.models  # noqa: F401


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)
    app.include_router(ui_router)
    app.include_router(agent_runs_router)
    app.include_router(dashboard_router)
    app.include_router(follow_ups_router)
    app.include_router(health_router)
    app.include_router(history_router)
    app.include_router(knowledge_router)
    app.include_router(memory_router)
    app.include_router(approvals_router)
    return app


app = create_app()
