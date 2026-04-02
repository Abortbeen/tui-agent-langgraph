"""File reading tool."""

from __future__ import annotations

import os
from typing import Any, Type

from pydantic import BaseModel, Field

from tui_agent.tools.base import AgentTool


class FileReadInput(BaseModel):
    """Input schema for the FileRead tool."""

    file_path: str = Field(description="Absolute or relative path to the file to read.")
    offset: int = Field(default=0, description="Line number to start reading from (0-based).")
    limit: int = Field(default=2000, description="Maximum number of lines to read.")


class FileReadTool(AgentTool):
    """Read file contents with optional line range.

    Returns file contents with line numbers. Supports reading partial
    files via offset and limit parameters for large files.
    """

    name: str = "file_read"
    description: str = (
        "Read the contents of a file. Returns lines with line numbers. "
        "Use offset and limit for large files to read specific sections."
    )
    args_schema: Type[BaseModel] = FileReadInput
    read_only: bool = True
    category: str = "file"

    async def _arun(
        self,
        file_path: str,
        offset: int = 0,
        limit: int = 2000,
        **kwargs: Any,
    ) -> str:
        """Read file contents.

        Args:
            file_path: Path to the file.
            offset: Starting line number (0-based).
            limit: Maximum lines to return.

        Returns:
            File contents with line numbers, or error message.
        """
        path = os.path.expanduser(file_path)

        if not os.path.exists(path):
            return f"Error: File '{path}' does not exist."

        if os.path.isdir(path):
            return f"Error: '{path}' is a directory, not a file. Use bash 'ls' to list directory contents."

        try:
            # Detect binary files
            with open(path, "rb") as f:
                chunk = f.read(8192)
                if b"\x00" in chunk:
                    return f"Error: '{path}' appears to be a binary file."

            with open(path, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()

            total_lines = len(lines)
            start = min(offset, total_lines)
            end = min(start + limit, total_lines)
            selected = lines[start:end]

            if not selected:
                if total_lines == 0:
                    return f"(empty file: {path})"
                return f"No lines in range [{start}:{end}] (file has {total_lines} lines)."

            numbered = []
            for i, line in enumerate(selected, start=start + 1):
                numbered.append(f"{i}\t{line.rstrip()}")

            result = "\n".join(numbered)

            if end < total_lines:
                result += f"\n\n... ({total_lines - end} more lines. Use offset={end} to continue.)"

            return result

        except PermissionError:
            return f"Error: Permission denied reading '{path}'."
        except Exception as e:
            return f"Error reading file: {e}"

    def _run(self, file_path: str, **kwargs: Any) -> str:
        """Synchronous fallback."""
        import asyncio
        return asyncio.get_event_loop().run_until_complete(
            self._arun(file_path, **kwargs)
        )
