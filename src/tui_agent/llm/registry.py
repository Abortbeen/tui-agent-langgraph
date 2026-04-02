"""Provider registry for managing multiple LLM providers."""

from __future__ import annotations

import logging
import os
from typing import Optional

from tui_agent.llm.provider import LLMProvider

logger = logging.getLogger(__name__)

_registry: Optional[ProviderRegistry] = None


class ProviderRegistry:
    """Registry that manages all available LLM providers.

    Lazily initializes providers and caches them. Provides lookup
    by provider name and model discovery across all providers.
    """

    def __init__(self) -> None:
        self._providers: dict[str, LLMProvider] = {}
        self._initialized = False

    def _ensure_initialized(self) -> None:
        """Lazily initialize all built-in providers."""
        if self._initialized:
            return
        self._initialized = True

        from tui_agent.llm.anthropic import AnthropicProvider
        from tui_agent.llm.google import GoogleProvider
        from tui_agent.llm.ollama import OllamaProvider
        from tui_agent.llm.openai import OpenAIProvider

        providers: list[LLMProvider] = [
            AnthropicProvider(api_key=os.environ.get("ANTHROPIC_API_KEY", "")),
            OpenAIProvider(api_key=os.environ.get("OPENAI_API_KEY", "")),
            GoogleProvider(api_key=os.environ.get("GOOGLE_API_KEY", "")),
            OllamaProvider(base_url=os.environ.get("OLLAMA_BASE_URL", "")),
        ]

        for p in providers:
            self._providers[p.name] = p
            if p.is_available():
                logger.info("Provider '%s' is available", p.name)
            else:
                logger.debug("Provider '%s' is not configured", p.name)

    def register(self, provider: LLMProvider) -> None:
        """Register a custom provider.

        Args:
            provider: Provider instance to register.
        """
        self._ensure_initialized()
        self._providers[provider.name] = provider
        logger.info("Registered custom provider: %s", provider.name)

    def get_provider(self, name: str) -> LLMProvider | None:
        """Get a provider by name.

        Args:
            name: Provider identifier.

        Returns:
            Provider instance or None if not found.
        """
        self._ensure_initialized()
        return self._providers.get(name)

    def list_providers(self) -> list[LLMProvider]:
        """List all registered providers.

        Returns:
            List of all provider instances.
        """
        self._ensure_initialized()
        return list(self._providers.values())

    def list_available_providers(self) -> list[LLMProvider]:
        """List only providers that are currently available/configured.

        Returns:
            List of available provider instances.
        """
        self._ensure_initialized()
        return [p for p in self._providers.values() if p.is_available()]

    def list_all_models(self) -> dict[str, list[str]]:
        """List all models grouped by provider.

        Returns:
            Dict mapping provider name to list of model identifiers.
        """
        self._ensure_initialized()
        result: dict[str, list[str]] = {}
        for p in self._providers.values():
            if p.is_available():
                result[p.name] = p.list_models()
        return result

    def find_provider_for_model(self, model: str) -> LLMProvider | None:
        """Find which provider serves a given model.

        Args:
            model: Model identifier to look up.

        Returns:
            Provider that serves the model, or None.
        """
        self._ensure_initialized()
        for p in self._providers.values():
            if model in p.list_models() and p.is_available():
                return p
        return None


def get_provider_registry() -> ProviderRegistry:
    """Get or create the global provider registry singleton.

    Returns:
        The singleton ProviderRegistry instance.
    """
    global _registry
    if _registry is None:
        _registry = ProviderRegistry()
    return _registry
