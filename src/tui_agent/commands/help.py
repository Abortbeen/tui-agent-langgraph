"""Help command."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry


async def handle_help(args: str, context: Any) -> str:
    """Show available commands and tools."""
    from tui_agent.commands.registry import get_command_registry
    from tui_agent.tools.registry import get_tool_registry

    lines = ["# Available Commands\n"]

    registry = get_command_registry()
    for cmd in registry.list_commands():
        usage = f" {cmd.usage}" if cmd.usage else ""
        lines.append(f"  /{cmd.name:<12} {cmd.description}{usage}")

    lines.append("\n# Available Tools\n")
    tool_reg = get_tool_registry()
    for cat, tools in sorted(tool_reg.get_tools_by_category().items()):
        lines.append(f"  [{cat}]")
        for tool in tools:
            lines.append(f"    {tool.name:<16} {tool.description[:60]}")

    lines.append("\n# Keyboard Shortcuts\n")
    lines.append("  Ctrl+C         Cancel current operation / Exit")
    lines.append("  Up/Down        Navigate input history")
    lines.append("  Ctrl+L         Clear screen")
    lines.append("  Tab            Toggle sidebar")

    return "\n".join(lines)


def register(registry: CommandRegistry) -> None:
    """Register the help command."""
    registry.register(
        "help",
        handle_help,
        description="Show this help message",
    )
