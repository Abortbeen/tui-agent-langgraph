"""Compact command - compress conversation context."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry


async def handle_compact(args: str, context: Any) -> str:
    """Compress the conversation context to save tokens.

    Summarizes older messages while keeping recent ones intact.
    """
    if hasattr(context, "compact_history"):
        result = await context.compact_history()
        return result

    return (
        "Context compaction requested. In a full implementation, this would:\n"
        "1. Take all messages except the last N\n"
        "2. Send them to the LLM with a 'summarize this conversation' prompt\n"
        "3. Replace the old messages with the summary\n"
        "4. Significantly reduce token usage for the next turn"
    )


def register(registry: CommandRegistry) -> None:
    registry.register(
        "compact",
        handle_compact,
        description="Compress conversation context to save tokens",
    )
