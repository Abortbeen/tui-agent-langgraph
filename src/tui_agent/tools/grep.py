"""Content search tool using regex."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Type

from pydantic import BaseModel, Field

from tui_agent.tools.base import AgentTool


class GrepInput(BaseModel):
    """Input schema for the Grep tool."""

    pattern: str = Field(description="Regex pattern to search for.")
    path: str = Field(default=".", description="File or directory to search in.")
    glob: str = Field(default="", description="Glob filter for files (e.g. '*.py').")
    case_insensitive: bool = Field(default=False, description="Case-insensitive search.")
    context: int = Field(default=0, description="Lines of context before and after each match.")
    limit: int = Field(default=200, description="Maximum number of matches to return.")


class GrepTool(AgentTool):
    """Search file contents using regex patterns.

    Searches through files for content matching a regex pattern.
    Supports file type filtering, context lines, and case-insensitive search.
    """

    name: str = "grep"
    description: str = (
        "Search for a regex pattern in file contents. "
        "Supports context lines, case-insensitive search, and file type filtering."
    )
    args_schema: Type[BaseModel] = GrepInput
    read_only: bool = True
    requires_working_dir: bool = True
    category: str = "search"

    async def _arun(
        self,
        pattern: str,
        path: str = ".",
        glob: str = "",
        case_insensitive: bool = False,
        context: int = 0,
        limit: int = 200,
        **kwargs: Any,
    ) -> str:
        """Search files for the regex pattern.

        Args:
            pattern: Regex pattern string.
            path: File or directory to search.
            glob: Optional glob filter.
            case_insensitive: Enable case-insensitive matching.
            context: Context lines around matches.
            limit: Max matches to return.

        Returns:
            Formatted search results with file paths and line numbers.
        """
        base = Path(os.path.expanduser(path))

        if not base.exists():
            return f"Error: '{base}' does not exist."

        flags = re.IGNORECASE if case_insensitive else 0
        try:
            regex = re.compile(pattern, flags)
        except re.error as e:
            return f"Error: Invalid regex pattern: {e}"

        # Collect files to search
        files: list[Path] = []
        if base.is_file():
            files = [base]
        else:
            glob_pattern = glob if glob else "**/*"
            try:
                for p in base.glob(glob_pattern):
                    if p.is_file():
                        parts = p.relative_to(base).parts
                        # Skip hidden directories
                        if not any(part.startswith(".") for part in parts[:-1]):
                            files.append(p)
            except Exception as e:
                return f"Error listing files: {e}"

        results: list[str] = []
        match_count = 0

        for filepath in sorted(files):
            try:
                with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                    lines = f.readlines()
            except (PermissionError, OSError):
                continue

            # Check if binary
            sample = "".join(lines[:10])
            if "\x00" in sample:
                continue

            file_matches: list[str] = []
            for i, line in enumerate(lines):
                if regex.search(line):
                    if match_count >= limit:
                        break

                    # Gather context
                    start = max(0, i - context)
                    end = min(len(lines), i + context + 1)

                    rel_path = filepath.relative_to(base) if base.is_dir() else filepath.name

                    if context > 0:
                        for j in range(start, end):
                            prefix = ">" if j == i else " "
                            file_matches.append(f"{rel_path}:{j + 1}{prefix} {lines[j].rstrip()}")
                        file_matches.append("--")
                    else:
                        file_matches.append(f"{rel_path}:{i + 1}: {line.rstrip()}")

                    match_count += 1

            if file_matches:
                results.extend(file_matches)

            if match_count >= limit:
                break

        if not results:
            return f"No matches for pattern '{pattern}' in '{base}'."

        output = "\n".join(results)
        if match_count >= limit:
            output += f"\n\n... (results limited to {limit} matches)"

        return output

    def _run(self, pattern: str, **kwargs: Any) -> str:
        import asyncio
        return asyncio.get_event_loop().run_until_complete(
            self._arun(pattern, **kwargs)
        )
