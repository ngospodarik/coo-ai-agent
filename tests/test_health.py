from apps.api.main import create_app
from apps.api.routes.health import health


def test_health() -> None:
    assert health() == {"status": "ok"}


def test_create_app() -> None:
    app = create_app()

    assert app.title == "assistant"
