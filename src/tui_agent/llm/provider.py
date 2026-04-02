"""Base provider abstraction for multi-model support."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel


class LLMProvider(ABC):
    """Abstract base class for LLM providers.

    Each provider (Anthropic, OpenAI, Google, Ollama) implements this
    interface to provide a unified way to create chat models.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique provider identifier (e.g. 'anthropic', 'openai')."""
        ...

    @property
    @abstractmethod
    def display_name(self) -> str:
        """Human-readable provider name."""
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Check if this provider is configured and available.

        Returns:
            True if the provider's API key is set or the service is reachable.
        """
        ...

    @abstractmethod
    def get_chat_model(self, model: str, **kwargs: Any) -> BaseChatModel:
        """Create a chat model instance for the given model name.

        Args:
            model: Model identifier (e.g. 'claude-sonnet-4-20250514').
            **kwargs: Additional model configuration.

        Returns:
            A LangChain BaseChatModel instance.
        """
        ...

    @abstractmethod
    def list_models(self) -> list[str]:
        """List available models for this provider.

        Returns:
            List of model identifier strings.
        """
        ...

    def get_default_model(self) -> str:
        """Get the default model for this provider.

        Returns:
            Default model identifier.
        """
        models = self.list_models()
        return models[0] if models else ""
