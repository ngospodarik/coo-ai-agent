from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from apps.api.web import get_web_app_html

router = APIRouter(tags=["ui"])


@router.get("/", response_class=HTMLResponse)
def web_app() -> HTMLResponse:
    return HTMLResponse(get_web_app_html())
