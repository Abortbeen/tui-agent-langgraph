"""Google (Gemini) LLM provider."""

from __future__ import annotations

import os
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel

from tui_agent.llm.provider import LLMProvider


class GoogleProvider(LLMProvider):
    """Provider for Google Gemini models."""

    MODELS = [
        "gemini-2.0-flash",
        "gemini-1.5-pro",
        "gemini-1.5-flash",
    ]

    def __init__(self, api_key: str = "") -> None:
        self._api_key = api_key or os.environ.get("GOOGLE_API_KEY", "")

    @property
    def name(self) -> str:
        return "google"

    @property
    def display_name(self) -> str:
        return "Google (Gemini)"

    def is_available(self) -> bool:
        return bool(self._api_key)

    def get_chat_model(self, model: str, **kwargs: Any) -> BaseChatModel:
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model,
            google_api_key=self._api_key,  # type: ignore[arg-type]
            temperature=kwargs.pop("temperature", 0.0),
            max_output_tokens=kwargs.pop("max_tokens", 8192),
            **kwargs,
        )

    def list_models(self) -> list[str]:
        return list(self.MODELS)
