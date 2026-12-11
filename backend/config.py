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

PLACEHOLDER_KEYS = {"", "your_api_key_here", "your_image_api_key_here", "sk-xxx", "changeme"}


def _is_endpoint_configured(api_key: str, base_url: str) -> bool:
    """Return True when a non-placeholder API key or local loopback endpoint is configured."""
    cleaned = (api_key or "").strip()
    if cleaned and cleaned not in PLACEHOLDER_KEYS:
        return True
    lowered_url = (base_url or "").lower()
    return "localhost" in lowered_url or "127.0.0.1" in lowered_url


def _normalize_local_api_key(api_key: str, base_url: str) -> str:
    """Provide a dummy bearer token for local endpoints when OpenAI SDK requires one."""
    if not api_key and ("localhost" in base_url.lower() or "127.0.0.1" in base_url.lower()):
        return "ollama-local"
    return api_key


@dataclass(frozen=True)
class LLMSettings:
    """Resolved OpenAI-compatible text model configuration."""

    base_url: str
    api_key: str
    model: str
    temperature: float
    timeout_seconds: float

    @property
    def is_configured(self) -> bool:
        """Return True when a non-placeholder API key or local endpoint is configured."""
        return _is_endpoint_configured(self.api_key, self.base_url)


@dataclass(frozen=True)
class ImageSettings:
    """Resolved OpenAI-compatible image generation configuration reserved for Phase 2."""

    base_url: str
    api_key: str
    model: str
    size: str
    quality: str
    timeout_seconds: float

    @property
    def is_configured(self) -> bool:
        """Return True when a non-placeholder image API key or local endpoint is configured."""
        return _is_endpoint_configured(self.api_key, self.base_url)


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
        or os.getenv("LLM_MODEL", "deepseek-flash").strip()
    )
    temperature = _safe_float(os.getenv("LLM_TEMPERATURE"), 0.6)
    timeout_seconds = _safe_float(os.getenv("LLM_TIMEOUT_SECONDS"), 90.0)

    api_key = _normalize_local_api_key(api_key, base_url)

    return LLMSettings(
        base_url=base_url,
        api_key=api_key,
        model=model,
        temperature=temperature,
        timeout_seconds=timeout_seconds,
    )


def load_image_settings(
    override_base_url: str | None = None,
    override_api_key: str | None = None,
    override_model: str | None = None,
    override_size: str | None = None,
    override_quality: str | None = None,
) -> ImageSettings:
    """Resolve Phase 2 image API settings from overrides with .env/environment fallback."""
    if ENV_PATH.exists():
        load_dotenv(ENV_PATH, override=False)

    base_url = (
        (override_base_url or "").strip()
        or os.getenv("IMAGE_BASE_URL", "https://api.openai.com/v1").strip()
    )
    api_key = (
        (override_api_key or "").strip()
        or os.getenv("IMAGE_API_KEY", "").strip()
    )
    model = (
        (override_model or "").strip()
        or os.getenv("IMAGE_MODEL", "gpt-image-1").strip()
    )
    size = (
        (override_size or "").strip()
        or os.getenv("IMAGE_SIZE", "1024x1024").strip()
    )
    quality = (
        (override_quality or "").strip()
        or os.getenv("IMAGE_QUALITY", "medium").strip()
    )
    timeout_seconds = _safe_float(os.getenv("IMAGE_TIMEOUT_SECONDS"), 120.0)
    api_key = _normalize_local_api_key(api_key, base_url)

    return ImageSettings(
        base_url=base_url,
        api_key=api_key,
        model=model,
        size=size,
        quality=quality,
        timeout_seconds=timeout_seconds,
    )
