"""Anthropic (Claude) LLM provider."""

from __future__ import annotations

import os
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel

from tui_agent.llm.provider import LLMProvider


class AnthropicProvider(LLMProvider):
    """Provider for Anthropic Claude models."""

    MODELS = [
        "claude-sonnet-4-20250514",
        "claude-3-5-sonnet-20241022",
        "claude-3-haiku-20240307",
        "claude-3-opus-20240229",
    ]

    def __init__(self, api_key: str = "") -> None:
        self._api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")

    @property
    def name(self) -> str:
        return "anthropic"

    @property
    def display_name(self) -> str:
        return "Anthropic (Claude)"

    def is_available(self) -> bool:
        return bool(self._api_key)

    def get_chat_model(self, model: str, **kwargs: Any) -> BaseChatModel:
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=model,
            api_key=self._api_key,  # type: ignore[arg-type]
            max_tokens=kwargs.pop("max_tokens", 8192),
            temperature=kwargs.pop("temperature", 0.0),
            streaming=kwargs.pop("streaming", True),
            **kwargs,
        )

    def list_models(self) -> list[str]:
        return list(self.MODELS)
