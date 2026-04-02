"""Web search tool."""

from __future__ import annotations

from typing import Any, Type

from pydantic import BaseModel, Field

from tui_agent.tools.base import AgentTool


class WebSearchInput(BaseModel):
    """Input schema for the WebSearch tool."""

    query: str = Field(description="Search query string.")
    max_results: int = Field(default=5, description="Maximum number of results.")


class WebSearchTool(AgentTool):
    """Search the web for information.

    Uses a simple HTTP-based search approach. In production, this could
    be connected to a search API (Google, Bing, etc.).
    """

    name: str = "web_search"
    description: str = (
        "Search the web for information. Returns titles, URLs, and snippets. "
        "Useful for finding documentation, solutions, and current information."
    )
    args_schema: Type[BaseModel] = WebSearchInput
    read_only: bool = True
    category: str = "web"

    async def _arun(self, query: str, max_results: int = 5, **kwargs: Any) -> str:
        """Perform a web search.

        Args:
            query: Search query.
            max_results: Max results to return.

        Returns:
            Formatted search results.
        """
        try:
            import httpx
        except ImportError:
            return "Error: httpx is required. Install with: pip install httpx"

        # Use DuckDuckGo HTML search as a free fallback
        try:
            async with httpx.AsyncClient(
                follow_redirects=True,
                timeout=15.0,
                headers={"User-Agent": "TUI-Agent/0.1"},
            ) as client:
                response = await client.get(
                    "https://html.duckduckgo.com/html/",
                    params={"q": query},
                )
                response.raise_for_status()

            return self._parse_ddg_html(response.text, max_results)

        except Exception as e:
            return f"Search error: {e}\n\nTip: Use web_fetch with a specific URL instead."

    @staticmethod
    def _parse_ddg_html(html: str, max_results: int) -> str:
        """Parse DuckDuckGo HTML results into readable text."""
        import re

        results: list[str] = []

        # Find result blocks
        blocks = re.findall(
            r'class="result__a"[^>]*href="([^"]*)"[^>]*>(.*?)</a>.*?'
            r'class="result__snippet"[^>]*>(.*?)</',
            html,
            re.DOTALL,
        )

        for i, (url, title, snippet) in enumerate(blocks[:max_results]):
            title = re.sub(r"<[^>]+>", "", title).strip()
            snippet = re.sub(r"<[^>]+>", "", snippet).strip()

            # Clean up DuckDuckGo redirect URLs
            if "uddg=" in url:
                match = re.search(r"uddg=([^&]+)", url)
                if match:
                    from urllib.parse import unquote
                    url = unquote(match.group(1))

            results.append(f"{i + 1}. {title}\n   {url}\n   {snippet}\n")

        if not results:
            return "No search results found."

        return "\n".join(results)

    def _run(self, query: str, **kwargs: Any) -> str:
        import asyncio
        return asyncio.get_event_loop().run_until_complete(self._arun(query, **kwargs))
