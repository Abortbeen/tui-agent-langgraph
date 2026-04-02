"""Ollama (local) LLM provider."""

from __future__ import annotations

import os
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel

from tui_agent.llm.provider import LLMProvider


class OllamaProvider(LLMProvider):
    """Provider for local Ollama models."""

    DEFAULT_MODELS = [
        "llama3.1:8b",
        "llama3.1:70b",
        "codellama:13b",
        "deepseek-coder-v2:16b",
        "qwen2.5-coder:7b",
    ]

    def __init__(self, base_url: str = "") -> None:
        self._base_url = base_url or os.environ.get(
            "OLLAMA_BASE_URL", "http://localhost:11434"
        )

    @property
    def name(self) -> str:
        return "ollama"

    @property
    def display_name(self) -> str:
        return "Ollama (Local)"

    def is_available(self) -> bool:
        """Check if Ollama is running by attempting a connection."""
        try:
            import httpx
            resp = httpx.get(f"{self._base_url}/api/tags", timeout=2.0)
            return resp.status_code == 200
        except Exception:
            return False

    def get_chat_model(self, model: str, **kwargs: Any) -> BaseChatModel:
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=model,
            base_url=self._base_url,
            temperature=kwargs.pop("temperature", 0.0),
            **kwargs,
        )

    def list_models(self) -> list[str]:
        """List models available on the Ollama server."""
        try:
            import httpx
            resp = httpx.get(f"{self._base_url}/api/tags", timeout=5.0)
            if resp.status_code == 200:
                data = resp.json()
                return [m["name"] for m in data.get("models", [])]
        except Exception:
            pass
        return list(self.DEFAULT_MODELS)
