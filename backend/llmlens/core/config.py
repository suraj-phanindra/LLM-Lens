"""Application configuration via environment variables."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "LLMLens"
    app_env: str = "development"
    debug: bool = True
    log_level: str = "INFO"

    # Database
    database_url: str = "postgresql+asyncpg://llmlens:llmlens@localhost:5432/llmlens"
    database_sync_url: str = "postgresql://llmlens:llmlens@localhost:5432/llmlens"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # LLM API Keys
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""
    perplexity_api_key: str = ""

    # Query execution
    default_runs_per_query: int = 30
    max_concurrent_llm_calls: int = 10

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
