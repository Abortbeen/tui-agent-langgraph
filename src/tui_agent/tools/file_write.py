"""File creation/overwrite tool."""

from __future__ import annotations

import os
from typing import Any, Type

from pydantic import BaseModel, Field

from tui_agent.tools.base import AgentTool


class FileWriteInput(BaseModel):
    """Input schema for the FileWrite tool."""

    file_path: str = Field(description="Absolute or relative path to the file to write.")
    content: str = Field(description="Complete content to write to the file.")


class FileWriteTool(AgentTool):
    """Write content to a file, creating it if it doesn't exist.

    Overwrites the entire file with the provided content.
    Creates parent directories as needed.
    """

    name: str = "file_write"
    description: str = (
        "Write content to a file, creating it if it doesn't exist. "
        "This overwrites the entire file. Use file_edit for partial modifications."
    )
    args_schema: Type[BaseModel] = FileWriteInput
    read_only: bool = False
    category: str = "file"

    async def _arun(self, file_path: str, content: str, **kwargs: Any) -> str:
        """Write content to the file.

        Args:
            file_path: Target file path.
            content: Content to write.

        Returns:
            Success or error message.
        """
        path = os.path.expanduser(file_path)

        try:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)

            existed = os.path.exists(path)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

            lines = content.count("\n") + (1 if content and not content.endswith("\n") else 0)
            action = "Updated" if existed else "Created"
            return f"{action} {path} ({lines} lines written)."

        except PermissionError:
            return f"Error: Permission denied writing to '{path}'."
        except Exception as e:
            return f"Error writing file: {e}"

    def _run(self, file_path: str, content: str, **kwargs: Any) -> str:
        import asyncio
        return asyncio.get_event_loop().run_until_complete(
            self._arun(file_path, content, **kwargs)
        )
