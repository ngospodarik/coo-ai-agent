from fastapi.testclient import TestClient

from apps.api.main import app


def test_root_ui_page_renders() -> None:
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "Панель ассистента" in response.text
    assert "Домашний экран" in response.text
    assert "/dashboard" in response.text
    assert "/follow-ups" in response.text
    assert "/knowledge/sync" in response.text
    assert "/agent-runs/daily-brief" in response.text
    assert "/agent-runs/meeting-prep" in response.text
    assert "База знаний" in response.text
    assert "Notes" in response.text
    assert "OmniFocus" in response.text
    assert "Обновить базу из источников" in response.text
    assert "Использованные заметки" in response.text
    assert "Сформировать бриф" in response.text
    assert "Подготовка ко встрече" in response.text
    assert "Follow-up inbox" in response.text
