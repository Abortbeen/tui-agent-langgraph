"""Commit command - create a git commit."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry


async def handle_commit(args: str, context: Any) -> str:
    """Create a git commit with the provided message or auto-generated one."""
    from tui_agent.utils.git import run_git_command

    working_dir = "."
    if hasattr(context, "working_directory"):
        working_dir = context.working_directory

    # Check status first
    status = await run_git_command("status --porcelain", working_dir)
    if not status.strip():
        return "No changes to commit."

    message = args.strip()
    if not message:
        # Show status and ask for message
        diff_stat = await run_git_command("diff --stat", working_dir)
        return (
            f"# Uncommitted Changes\n\n```\n{status}\n```\n\n"
            f"```\n{diff_stat}\n```\n\n"
            "Usage: /commit <message>"
        )

    # Stage all changes and commit
    await run_git_command("add -A", working_dir)
    result = await run_git_command(f'commit -m "{message}"', working_dir)
    return result


def register(registry: CommandRegistry) -> None:
    registry.register("commit", handle_commit, description="Create a git commit", usage="[message]")
