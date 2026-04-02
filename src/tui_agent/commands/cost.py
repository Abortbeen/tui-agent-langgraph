"""Cost tracking command."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry


async def handle_cost(args: str, context: Any) -> str:
    """Display token usage and cost breakdown."""
    if hasattr(context, "get_cost_summary"):
        return context.get_cost_summary()

    return (
        "# Cost Summary\n\n"
        "  Session tokens:  0\n"
        "  Session cost:    $0.0000\n"
        "  Current model:   unknown\n\n"
        "Cost tracking is updated after each LLM call."
    )


def register(registry: CommandRegistry) -> None:
    registry.register("cost", handle_cost, description="Show token usage and cost")
