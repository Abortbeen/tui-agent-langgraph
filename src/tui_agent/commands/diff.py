"""Diff command - show git diff."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry


async def handle_diff(args: str, context: Any) -> str:
    """Show git diff for the working directory."""
    from tui_agent.utils.git import run_git_command

    working_dir = "."
    if hasattr(context, "working_directory"):
        working_dir = context.working_directory

    if args.strip():
        result = await run_git_command(f"diff {args.strip()}", working_dir)
    else:
        result = await run_git_command("diff", working_dir)

    return result if result.strip() else "No changes detected."


def register(registry: CommandRegistry) -> None:
    registry.register("diff", handle_diff, description="Show git diff", usage="[args]")
