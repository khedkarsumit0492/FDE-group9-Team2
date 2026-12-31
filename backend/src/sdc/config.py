"""Settings loaded from environment variables (prefix ``SDC_``) or a ``.env`` file."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/src/sdc/config.py -> repo root is three parents above ``src``
_REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SDC_", env_file=".env", extra="ignore")

    app_name: str = "Settlement Desk Copilot API"
    debug: bool = False
    api_prefix: str = "/api"
    cors_origins: list[str] = ["http://localhost:5173"]
    host: str = "127.0.0.1"
    port: int = 8000

    data_dir: Path = _REPO_ROOT / "data" / "sample"

    triage_engine: Literal["rules", "bedrock"] = "rules"
    aws_region: str = "us-east-1"
    bedrock_model_id: str = "us.anthropic.claude-haiku-4-5-20251001-v1:0"


@lru_cache
def get_settings() -> Settings:
    return Settings()
