"""Base tool class with common functionality."""

from __future__ import annotations

from langchain_core.tools import BaseTool as LangChainBaseTool


class AgentTool(LangChainBaseTool):
    """Extended base tool with agent-specific metadata.

    All agent tools inherit from this to get consistent behavior
    around permission classification and working directory support.
    """

    read_only: bool = False
    """Whether this tool only reads data (no side effects)."""

    requires_working_dir: bool = False
    """Whether this tool needs the working directory injected."""

    category: str = "general"
    """Tool category for grouping in help/UI."""
