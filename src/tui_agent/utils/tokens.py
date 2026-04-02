"""Token counting utilities."""

from __future__ import annotations

import logging
from typing import Any

from langchain_core.messages import BaseMessage

logger = logging.getLogger(__name__)

# Approximate tokens per character for fallback estimation
CHARS_PER_TOKEN = 4


def count_message_tokens(messages: list[BaseMessage], model: str = "") -> int:
    """Count tokens in a list of messages.

    Uses tiktoken for OpenAI models, falls back to character-based
    estimation for other providers.

    Args:
        messages: Messages to count tokens for.
        model: Model name for tokenizer selection.

    Returns:
        Estimated token count.
    """
    total_text = ""
    for msg in messages:
        content = msg.content
        if isinstance(content, str):
            total_text += content
        elif isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and "text" in block:
                    total_text += block["text"]
                elif isinstance(block, str):
                    total_text += block

    # Try tiktoken for OpenAI models
    if "gpt" in model or "o1" in model:
        try:
            import tiktoken
            try:
                enc = tiktoken.encoding_for_model(model)
            except KeyError:
                enc = tiktoken.get_encoding("cl100k_base")
            return len(enc.encode(total_text))
        except ImportError:
            pass

    # Fallback: character-based estimation
    return len(total_text) // CHARS_PER_TOKEN


def count_string_tokens(text: str, model: str = "") -> int:
    """Count tokens in a plain string.

    Args:
        text: Text to count tokens for.
        model: Model name for tokenizer selection.

    Returns:
        Estimated token count.
    """
    if "gpt" in model or "o1" in model:
        try:
            import tiktoken
            try:
                enc = tiktoken.encoding_for_model(model)
            except KeyError:
                enc = tiktoken.get_encoding("cl100k_base")
            return len(enc.encode(text))
        except ImportError:
            pass

    return len(text) // CHARS_PER_TOKEN


def estimate_remaining_context(
    current_tokens: int,
    model: str = "",
    context_window: int | None = None,
) -> int:
    """Estimate remaining context window capacity.

    Args:
        current_tokens: Current token usage.
        model: Model name for context window lookup.
        context_window: Override context window size.

    Returns:
        Estimated remaining tokens.
    """
    if context_window is None:
        windows: dict[str, int] = {
            "claude-sonnet-4-20250514": 200_000,
            "claude-3-5-sonnet-20241022": 200_000,
            "claude-3-haiku-20240307": 200_000,
            "claude-3-opus-20240229": 200_000,
            "gpt-4o": 128_000,
            "gpt-4o-mini": 128_000,
            "gpt-4-turbo": 128_000,
            "gemini-2.0-flash": 1_000_000,
            "gemini-1.5-pro": 2_000_000,
        }
        context_window = windows.get(model, 128_000)

    return max(0, context_window - current_tokens)
