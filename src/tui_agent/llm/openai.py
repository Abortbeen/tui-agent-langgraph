"""OpenAI (GPT) LLM provider."""

from __future__ import annotations

import os
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel

from tui_agent.llm.provider import LLMProvider


class OpenAIProvider(LLMProvider):
    """Provider for OpenAI GPT models."""

    MODELS = [
        "gpt-4o",
        "gpt-4o-mini",
        "gpt-4-turbo",
        "gpt-3.5-turbo",
    ]

    def __init__(self, api_key: str = "") -> None:
        self._api_key = api_key or os.environ.get("OPENAI_API_KEY", "")

    @property
    def name(self) -> str:
        return "openai"

    @property
    def display_name(self) -> str:
        return "OpenAI (GPT)"

    def is_available(self) -> bool:
        return bool(self._api_key)

    def get_chat_model(self, model: str, **kwargs: Any) -> BaseChatModel:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model,
            api_key=self._api_key,  # type: ignore[arg-type]
            temperature=kwargs.pop("temperature", 0.0),
            streaming=kwargs.pop("streaming", True),
            max_tokens=kwargs.pop("max_tokens", 8192),
            **kwargs,
        )

    def list_models(self) -> list[str]:
        return list(self.MODELS)
