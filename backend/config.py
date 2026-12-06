"""Runtime configuration and provider resolution."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"
if ENV_PATH.exists():
    load_dotenv(ENV_PATH, override=False)

PLACEHOLDER_KEYS = {"", "your_api_key_here", "sk-xxx", "changeme"}


@dataclass(frozen=True)
class LLMSettings:
    """Resolved OpenAI-compatible model configuration."""

    base_url: str
    api_key: str
    model: str
    temperature: float
    timeout_seconds: float

    @property
    def is_configured(self) -> bool:
        """Return True when a non-placeholder API key or local Ollama endpoint is configured."""
        cleaned = (self.api_key or "").strip()
        if cleaned and cleaned not in PLACEHOLDER_KEYS:
            return True
        lowered_url = (self.base_url or "").lower()
        return "localhost" in lowered_url or "127.0.0.1" in lowered_url


def _safe_float(raw: str | None, default: float) -> float:
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def load_llm_settings(
    override_base_url: str | None = None,
    override_api_key: str | None = None,
    override_model: str | None = None,
) -> LLMSettings:
    """Resolve LLM settings from request overrides with .env/environment fallback."""
    if ENV_PATH.exists():
        load_dotenv(ENV_PATH, override=False)

    base_url = (
        (override_base_url or "").strip()
        or os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1").strip()
    )
    api_key = (
        (override_api_key or "").strip()
        or os.getenv("LLM_API_KEY", "").strip()
    )
    model = (
        (override_model or "").strip()
        or os.getenv("LLM_MODEL", "deepseek-chat").strip()
    )
    temperature = _safe_float(os.getenv("LLM_TEMPERATURE"), 0.6)
    timeout_seconds = _safe_float(os.getenv("LLM_TIMEOUT_SECONDS"), 90.0)

    # Local Ollama endpoints often ignore api_key, but OpenAI SDK expects a non-empty string.
    if not api_key and ("localhost" in base_url.lower() or "127.0.0.1" in base_url.lower()):
        api_key = "ollama-local"

    return LLMSettings(
        base_url=base_url,
        api_key=api_key,
        model=model,
        temperature=temperature,
        timeout_seconds=timeout_seconds,
    )
