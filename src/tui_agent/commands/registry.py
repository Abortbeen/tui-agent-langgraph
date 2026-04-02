"""Slash command registry."""

from __future__ import annotations

import logging
from typing import Any, Callable, Awaitable, Optional

logger = logging.getLogger(__name__)

# Command handler type: takes (args_string, app_context) -> result string
CommandHandler = Callable[[str, Any], Awaitable[str]]

_registry: Optional[CommandRegistry] = None


class CommandInfo:
    """Metadata about a registered slash command."""

    def __init__(
        self,
        name: str,
        handler: CommandHandler,
        description: str = "",
        usage: str = "",
    ) -> None:
        self.name = name
        self.handler = handler
        self.description = description
        self.usage = usage


class CommandRegistry:
    """Registry for slash commands."""

    def __init__(self) -> None:
        self._commands: dict[str, CommandInfo] = {}
        self._initialized = False

    def _ensure_initialized(self) -> None:
        if self._initialized:
            return
        self._initialized = True

        from tui_agent.commands.help import register as reg_help
        from tui_agent.commands.model import register as reg_model
        from tui_agent.commands.compact import register as reg_compact
        from tui_agent.commands.clear import register as reg_clear
        from tui_agent.commands.cost import register as reg_cost
        from tui_agent.commands.diff import register as reg_diff
        from tui_agent.commands.config import register as reg_config
        from tui_agent.commands.commit import register as reg_commit

        for reg_fn in [reg_help, reg_model, reg_compact, reg_clear, reg_cost, reg_diff, reg_config, reg_commit]:
            reg_fn(self)

    def register(
        self,
        name: str,
        handler: CommandHandler,
        description: str = "",
        usage: str = "",
    ) -> None:
        """Register a slash command.

        Args:
            name: Command name without the leading slash.
            handler: Async function to handle the command.
            description: Short description for /help.
            usage: Usage example string.
        """
        self._commands[name] = CommandInfo(name, handler, description, usage)
        logger.debug("Registered command: /%s", name)

    async def execute(self, command_text: str, context: Any) -> str:
        """Parse and execute a slash command.

        Args:
            command_text: Full command string (e.g. '/model gpt-4o').
            context: Application context passed to the handler.

        Returns:
            Result string from the command handler.
        """
        self._ensure_initialized()

        text = command_text.lstrip("/").strip()
        parts = text.split(None, 1)
        name = parts[0] if parts else ""
        args = parts[1] if len(parts) > 1 else ""

        cmd = self._commands.get(name)
        if cmd is None:
            available = ", ".join(sorted(self._commands.keys()))
            return f"Unknown command: /{name}\nAvailable: {available}"

        try:
            return await cmd.handler(args, context)
        except Exception as e:
            return f"Error executing /{name}: {e}"

    def list_commands(self) -> list[CommandInfo]:
        """List all registered commands."""
        self._ensure_initialized()
        return sorted(self._commands.values(), key=lambda c: c.name)


def get_command_registry() -> CommandRegistry:
    """Get or create the global command registry singleton."""
    global _registry
    if _registry is None:
        _registry = CommandRegistry()
    return _registry
