from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="governed-finance-copilot", alias="APP_NAME")
    app_env: str = Field(default="local", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    database_url: str = Field(
        default="postgresql+psycopg://app:app@localhost:5432/finance_agent", alias="DATABASE_URL"
    )

    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    openai_embedding_model: str = Field(
        default="text-embedding-3-small",
        alias="OPENAI_EMBEDDING_MODEL",
    )

    enable_langfuse: bool = Field(default=False, alias="ENABLE_LANGFUSE")
    langfuse_public_key: str | None = Field(default=None, alias="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str | None = Field(default=None, alias="LANGFUSE_SECRET_KEY")
    langfuse_host: str | None = Field(default=None, alias="LANGFUSE_HOST")

    abstain_confidence_threshold: float = 0.42
    max_tool_calls: int = 3


def load_yaml_config(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"Config file {path} must be a mapping.")
    return data


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    app_cfg = load_yaml_config("configs/app.yaml")
    settings.abstain_confidence_threshold = float(
        app_cfg.get("abstain_confidence_threshold", settings.abstain_confidence_threshold)
    )
    settings.max_tool_calls = int(app_cfg.get("max_tool_calls", settings.max_tool_calls))
    return settings
