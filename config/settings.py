"""Centralized runtime settings loaded securely from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Typed application settings."""

    project_name: str = "PathForge AI — Learning Path Generator"
    project_version: str = "1.0.0"

    # LLM settings
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "").strip()
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    gemini_temperature: float = float(os.getenv("GEMINI_TEMPERATURE", "0.2"))
    execution_mode: str = os.getenv("APP_EXECUTION_MODE", "auto").strip().lower()

    # Redis cache settings
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0").strip()
    cache_ttl_seconds: int = int(os.getenv("CACHE_TTL_SECONDS", "3600"))
    enable_cache: bool = _as_bool(os.getenv("ENABLE_CACHE"), default=True)

    # Langfuse observability settings
    langfuse_public_key: str = os.getenv("LANGFUSE_PUBLIC_KEY", "").strip()
    langfuse_secret_key: str = os.getenv("LANGFUSE_SECRET_KEY", "").strip()
    langfuse_host: str = (
        os.getenv("LANGFUSE_HOST") or os.getenv("LANGFUSE_BASE_URL") or "https://cloud.langfuse.com"
    ).strip()
    enable_langfuse: bool = _as_bool(os.getenv("ENABLE_LANGFUSE"), default=True)

    # Guardrails settings
    min_input_length: int = int(os.getenv("MIN_INPUT_LENGTH", "2"))
    max_input_length: int = int(os.getenv("MAX_INPUT_LENGTH", "300"))
    max_stages: int = int(os.getenv("MAX_STAGES", "6"))
    max_topics: int = int(os.getenv("MAX_TOPICS", "12"))

    # Gradio settings
    gradio_server_name: str = os.getenv("GRADIO_SERVER_NAME", "127.0.0.1").strip()
    gradio_server_port: int = int(os.getenv("GRADIO_SERVER_PORT", "7860"))
    gradio_share: bool = _as_bool(os.getenv("GRADIO_SHARE"), default=False)

    # Paths
    data_dir: Path = PROJECT_ROOT / "data"
    eval_reports_dir: Path = PROJECT_ROOT / "evaluation" / "reports"

    @property
    def has_valid_gemini_key(self) -> bool:
        key = self.google_api_key
        if not key:
            return False
        lowered = key.lower()
        return not (
            lowered.startswith("your_")
            or "placeholder" in lowered
            or lowered == "changeme"
        )

    @property
    def has_langfuse_keys(self) -> bool:
        return bool(self.langfuse_public_key and self.langfuse_secret_key)


settings = Settings()
