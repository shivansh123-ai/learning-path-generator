"""Step 3: LLM Configuration using LangChain's init_chat_model() with Google Gemini.

Handles:
- Secure API key loading via config.settings (never hardcoded)
- Lazy import checking so the app still starts gracefully if LangChain packages
  aren't installed yet or no API key is configured
- Clear runtime status reporting for the UI and diagnostics
"""

from __future__ import annotations

import importlib.util
import os
from functools import lru_cache
from typing import Any

from config.settings import settings


def langchain_stack_available() -> bool:
    """Return True if core LangChain + Google GenAI packages are installed."""
    return all(
        importlib.util.find_spec(pkg) is not None
        for pkg in ("langchain", "langchain_core", "langchain_google_genai")
    )


def get_llm_status() -> dict[str, Any]:
    """Return human-readable LLM readiness diagnostics (never exposes key value)."""
    has_packages = langchain_stack_available()
    has_key = settings.has_valid_gemini_key

    if settings.execution_mode == "demo":
        mode = "DEMO_FALLBACK"
        reason = "APP_EXECUTION_MODE is set to 'demo'."
    elif not has_packages:
        mode = "DEMO_FALLBACK"
        reason = "Install requirements.txt (langchain, langchain-google-genai) to enable live Gemini calls."
    elif not has_key:
        mode = "DEMO_FALLBACK"
        reason = "GOOGLE_API_KEY not configured in .env; running honest local simulation fallback."
    else:
        mode = "LIVE_GEMINI"
        reason = f"Live Gemini model '{settings.gemini_model}' ready via init_chat_model()."

    return {
        "mode": mode,
        "model_name": settings.gemini_model,
        "temperature": settings.gemini_temperature,
        "langchain_installed": has_packages,
        "api_key_configured": has_key,
        "reason": reason,
    }


@lru_cache(maxsize=2)
def get_chat_model(temperature: float | None = None) -> Any | None:
    """Initialize and return a Google Gemini chat model using init_chat_model().

    Returns None if live execution is disabled, packages are missing, or API key
    is not configured, allowing the workflow to switch transparently to demo mode.
    """
    status = get_llm_status()
    if status["mode"] != "LIVE_GEMINI":
        return None

    os.environ["GOOGLE_API_KEY"] = settings.google_api_key
    from langchain.chat_models import init_chat_model

    temp = settings.gemini_temperature if temperature is None else temperature
    return init_chat_model(
        model=settings.gemini_model,
        model_provider="google_genai",
        temperature=temp,
    )
