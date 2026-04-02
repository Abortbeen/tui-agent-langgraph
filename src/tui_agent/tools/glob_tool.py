"""File pattern matching tool."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Type

from pydantic import BaseModel, Field

from tui_agent.tools.base import AgentTool


class GlobInput(BaseModel):
    """Input schema for the Glob tool."""

    pattern: str = Field(description="Glob pattern (e.g. '**/*.py', 'src/**/*.ts').")
    path: str = Field(default=".", description="Directory to search in.")
    limit: int = Field(default=200, description="Maximum number of results.")


class GlobTool(AgentTool):
    """Find files matching glob patterns.

    Fast file discovery using Python's pathlib glob. Useful for finding
    files by name pattern before reading or editing them.
    """

    name: str = "glob"
    description: str = (
        "Find files matching a glob pattern. Supports ** for recursive matching. "
        "Returns file paths sorted by modification time (newest first)."
    )
    args_schema: Type[BaseModel] = GlobInput
    read_only: bool = True
    requires_working_dir: bool = True
    category: str = "search"

    async def _arun(
        self,
        pattern: str,
        path: str = ".",
        limit: int = 200,
        **kwargs: Any,
    ) -> str:
        """Find files matching the glob pattern.

        Args:
            pattern: Glob pattern string.
            path: Base directory for the search.
            limit: Max results to return.

        Returns:
            Newline-separated list of matching file paths.
        """
        base = Path(os.path.expanduser(path))

        if not base.exists():
            return f"Error: Directory '{base}' does not exist."

        if not base.is_dir():
            return f"Error: '{base}' is not a directory."

        try:
            matches = list(base.glob(pattern))

            # Filter to files only, skip hidden dirs like .git
            files = []
            for m in matches:
                if m.is_file():
                    parts = m.relative_to(base).parts
                    if not any(p.startswith(".git") and p != ".gitignore" for p in parts):
                        files.append(m)

            # Sort by modification time (newest first)
            files.sort(key=lambda p: p.stat().st_mtime, reverse=True)

            if not files:
                return f"No files matching '{pattern}' in '{base}'."

            total = len(files)
            files = files[:limit]

            lines = [str(f.relative_to(base)) for f in files]
            result = "\n".join(lines)

            if total > limit:
                result += f"\n\n... ({total - limit} more files not shown)"

            return result

        except Exception as e:
            return f"Error searching for pattern: {e}"

    def _run(self, pattern: str, **kwargs: Any) -> str:
        import asyncio
        return asyncio.get_event_loop().run_until_complete(
            self._arun(pattern, **kwargs)
        )
