"""Clear command."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry


async def handle_clear(args: str, context: Any) -> str:
    """Clear the chat display and optionally reset conversation state."""
    if hasattr(context, "clear_chat"):
        context.clear_chat()
        return "Chat cleared."
    return "Chat cleared."


def register(registry: CommandRegistry) -> None:
    registry.register("clear", handle_clear, description="Clear chat display")
