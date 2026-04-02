"""Git utility functions."""

from __future__ import annotations

import asyncio
import os


async def run_git_command(args: str, working_directory: str = ".") -> str:
    """Run a git command and return its output.

    Args:
        args: Git subcommand and arguments (e.g. 'status --short').
        working_directory: Directory to run the command in.

    Returns:
        Combined stdout/stderr output.
    """
    cwd = os.path.expanduser(working_directory)

    try:
        process = await asyncio.create_subprocess_shell(
            f"git {args}",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=cwd,
        )
        stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=30)

        output = ""
        if stdout:
            output += stdout.decode("utf-8", errors="replace")
        if stderr:
            output += stderr.decode("utf-8", errors="replace")

        return output.strip()

    except asyncio.TimeoutError:
        return "Error: Git command timed out."
    except Exception as e:
        return f"Error running git: {e}"


async def get_git_root(working_directory: str = ".") -> str | None:
    """Find the git repository root.

    Args:
        working_directory: Starting directory.

    Returns:
        Repository root path, or None if not in a git repo.
    """
    result = await run_git_command("rev-parse --show-toplevel", working_directory)
    if result.startswith("Error") or result.startswith("fatal"):
        return None
    return result.strip()


async def get_current_branch(working_directory: str = ".") -> str:
    """Get the current git branch name.

    Args:
        working_directory: Repository directory.

    Returns:
        Branch name or 'detached HEAD'.
    """
    result = await run_git_command("branch --show-current", working_directory)
    return result.strip() if result and not result.startswith("Error") else "detached HEAD"


async def get_git_status(working_directory: str = ".") -> str:
    """Get a short git status.

    Args:
        working_directory: Repository directory.

    Returns:
        Short status output.
    """
    return await run_git_command("status --short", working_directory)


async def is_git_repo(working_directory: str = ".") -> bool:
    """Check if the working directory is inside a git repository.

    Args:
        working_directory: Directory to check.

    Returns:
        True if inside a git repo.
    """
    root = await get_git_root(working_directory)
    return root is not None
