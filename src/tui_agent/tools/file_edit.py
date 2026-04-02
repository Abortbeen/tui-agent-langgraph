"""Partial file modification tool."""

from __future__ import annotations

import os
from typing import Any, Type

from pydantic import BaseModel, Field

from tui_agent.tools.base import AgentTool


class FileEditInput(BaseModel):
    """Input schema for the FileEdit tool."""

    file_path: str = Field(description="Path to the file to edit.")
    old_string: str = Field(description="Exact string to find and replace.")
    new_string: str = Field(description="Replacement string.")
    replace_all: bool = Field(
        default=False,
        description="If True, replace all occurrences. Otherwise replace only the first.",
    )


class FileEditTool(AgentTool):
    """Edit a file by replacing exact string matches.

    Performs precise string replacement in files. The old_string must
    match exactly (including whitespace and indentation). This is safer
    than overwriting the entire file for small changes.
    """

    name: str = "file_edit"
    description: str = (
        "Edit a file by replacing an exact string with a new string. "
        "The old_string must be unique in the file unless replace_all is True. "
        "Preserves the rest of the file unchanged."
    )
    args_schema: Type[BaseModel] = FileEditInput
    read_only: bool = False
    category: str = "file"

    async def _arun(
        self,
        file_path: str,
        old_string: str,
        new_string: str,
        replace_all: bool = False,
        **kwargs: Any,
    ) -> str:
        """Perform the string replacement.

        Args:
            file_path: Target file path.
            old_string: Exact text to find.
            new_string: Replacement text.
            replace_all: Replace all occurrences if True.

        Returns:
            Success message with change summary, or error.
        """
        path = os.path.expanduser(file_path)

        if not os.path.exists(path):
            return f"Error: File '{path}' does not exist."

        if old_string == new_string:
            return "Error: old_string and new_string are identical."

        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()

            count = content.count(old_string)

            if count == 0:
                # Provide helpful context for debugging
                lines = content.split("\n")
                preview = "\n".join(lines[:20])
                return (
                    f"Error: old_string not found in '{path}'.\n"
                    f"File preview (first 20 lines):\n{preview}"
                )

            if count > 1 and not replace_all:
                return (
                    f"Error: old_string found {count} times in '{path}'. "
                    "Provide more context to make it unique, or set replace_all=True."
                )

            if replace_all:
                new_content = content.replace(old_string, new_string)
                replacements = count
            else:
                new_content = content.replace(old_string, new_string, 1)
                replacements = 1

            with open(path, "w", encoding="utf-8") as f:
                f.write(new_content)

            return f"Edited {path}: {replacements} replacement(s) made."

        except PermissionError:
            return f"Error: Permission denied editing '{path}'."
        except Exception as e:
            return f"Error editing file: {e}"

    def _run(self, file_path: str, old_string: str, new_string: str, **kwargs: Any) -> str:
        import asyncio
        return asyncio.get_event_loop().run_until_complete(
            self._arun(file_path, old_string, new_string, **kwargs)
        )
