from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "assistant"
    app_env: str = "dev"
    debug: bool = True

    api_host: str = "0.0.0.0"
    api_port: int = 8000

    database_url: str = "postgresql+psycopg://assistant:assistant@localhost:5432/assistant"
    log_level: str = "INFO"
    openai_api_key: str | None = None
    openai_model: str = "gpt-5"
    openai_reasoning_effort: str = "low"
    openai_timeout_seconds: float = 30.0
    local_memory_path: str = ".assistant-data/memory.json"
    local_history_path: str = ".assistant-data/history.json"
    local_follow_ups_path: str = ".assistant-data/follow-ups.json"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
