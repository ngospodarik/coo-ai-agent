from core.config import Settings


def test_settings_defaults() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_name == "assistant"
    assert settings.api_port == 8000
    assert settings.log_level == "INFO"
