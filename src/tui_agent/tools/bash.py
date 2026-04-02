"""Shell command execution tool."""

from __future__ import annotations

import asyncio
import os
from typing import Any, Type

from pydantic import BaseModel, Field

from tui_agent.tools.base import AgentTool


class BashInput(BaseModel):
    """Input schema for the Bash tool."""

    command: str = Field(description="The shell command to execute.")
    working_directory: str = Field(
        default=".",
        description="Working directory for command execution.",
    )
    timeout: int = Field(
        default=120,
        description="Timeout in seconds (max 600).",
    )


class BashTool(AgentTool):
    """Execute shell commands and return their output.

    Runs commands in a subprocess with configurable timeout and working
    directory. Captures both stdout and stderr.
    """

    name: str = "bash"
    description: str = (
        "Execute a shell command and return its output. "
        "Use for running scripts, git commands, build tools, etc. "
        "Commands run in a subprocess with a configurable timeout."
    )
    args_schema: Type[BaseModel] = BashInput
    read_only: bool = False
    requires_working_dir: bool = True
    category: str = "shell"

    async def _arun(
        self,
        command: str,
        working_directory: str = ".",
        timeout: int = 120,
        **kwargs: Any,
    ) -> str:
        """Execute the shell command asynchronously.

        Args:
            command: Shell command string to execute.
            working_directory: Directory to run the command in.
            timeout: Maximum execution time in seconds.

        Returns:
            Combined stdout and stderr output.
        """
        timeout = min(timeout, 600)
        cwd = os.path.expanduser(working_directory)

        if not os.path.isdir(cwd):
            return f"Error: Directory '{cwd}' does not exist."

        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
                env={**os.environ},
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(), timeout=timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                return f"Error: Command timed out after {timeout} seconds."

            output_parts: list[str] = []
            if stdout:
                output_parts.append(stdout.decode("utf-8", errors="replace"))
            if stderr:
                output_parts.append(stderr.decode("utf-8", errors="replace"))

            output = "\n".join(output_parts).strip()

            if process.returncode != 0:
                output = f"Exit code: {process.returncode}\n{output}"

            return output if output else "(no output)"

        except Exception as e:
            return f"Error executing command: {e}"

    def _run(self, command: str, **kwargs: Any) -> str:
        """Synchronous fallback."""
        return asyncio.get_event_loop().run_until_complete(
            self._arun(command, **kwargs)
        )
