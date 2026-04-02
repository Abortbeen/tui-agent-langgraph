"""Tool registry for managing available agent tools."""

from __future__ import annotations

import logging
from typing import Optional

from langchain_core.tools import BaseTool

from tui_agent.tools.base import AgentTool

logger = logging.getLogger(__name__)

_registry: Optional[ToolRegistry] = None


class ToolRegistry:
    """Registry managing all available tools for the agent.

    Lazily initializes built-in tools and supports registration
    of custom tools at runtime.
    """

    def __init__(self) -> None:
        self._tools: dict[str, AgentTool] = {}
        self._initialized = False

    def _ensure_initialized(self) -> None:
        """Lazily initialize all built-in tools."""
        if self._initialized:
            return
        self._initialized = True

        from tui_agent.tools.bash import BashTool
        from tui_agent.tools.file_edit import FileEditTool
        from tui_agent.tools.file_read import FileReadTool
        from tui_agent.tools.file_write import FileWriteTool
        from tui_agent.tools.glob_tool import GlobTool
        from tui_agent.tools.grep import GrepTool
        from tui_agent.tools.web_fetch import WebFetchTool
        from tui_agent.tools.web_search import WebSearchTool

        built_in: list[AgentTool] = [
            BashTool(),
            FileReadTool(),
            FileWriteTool(),
            FileEditTool(),
            GlobTool(),
            GrepTool(),
            WebFetchTool(),
            WebSearchTool(),
        ]

        for tool in built_in:
            self._tools[tool.name] = tool
            logger.debug("Registered tool: %s", tool.name)

    def register(self, tool: AgentTool) -> None:
        """Register a custom tool.

        Args:
            tool: Tool instance to register.
        """
        self._ensure_initialized()
        self._tools[tool.name] = tool
        logger.info("Registered custom tool: %s", tool.name)

    def unregister(self, name: str) -> bool:
        """Unregister a tool by name.

        Args:
            name: Tool name to remove.

        Returns:
            True if the tool was found and removed.
        """
        self._ensure_initialized()
        if name in self._tools:
            del self._tools[name]
            return True
        return False

    def get_tool(self, name: str) -> AgentTool | None:
        """Get a tool by name.

        Args:
            name: Tool identifier.

        Returns:
            Tool instance or None.
        """
        self._ensure_initialized()
        return self._tools.get(name)

    def list_tools(self) -> list[AgentTool]:
        """List all registered tools.

        Returns:
            List of all tool instances.
        """
        self._ensure_initialized()
        return list(self._tools.values())

    def get_langchain_tools(self) -> list[BaseTool]:
        """Get tools as LangChain BaseTool list for LLM binding.

        Returns:
            List of tools compatible with LangChain's bind_tools.
        """
        self._ensure_initialized()
        return list(self._tools.values())

    def get_tools_by_category(self) -> dict[str, list[AgentTool]]:
        """Group tools by category.

        Returns:
            Dict mapping category name to list of tools.
        """
        self._ensure_initialized()
        categories: dict[str, list[AgentTool]] = {}
        for tool in self._tools.values():
            cat = getattr(tool, "category", "general")
            categories.setdefault(cat, []).append(tool)
        return categories


def get_tool_registry() -> ToolRegistry:
    """Get or create the global tool registry singleton.

    Returns:
        The singleton ToolRegistry instance.
    """
    global _registry
    if _registry is None:
        _registry = ToolRegistry()
    return _registry
