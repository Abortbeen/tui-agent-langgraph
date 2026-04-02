"""URL content fetching tool."""

from __future__ import annotations

import re
from typing import Any, Type

from pydantic import BaseModel, Field

from tui_agent.tools.base import AgentTool


class WebFetchInput(BaseModel):
    """Input schema for the WebFetch tool."""

    url: str = Field(description="URL to fetch content from.")
    max_length: int = Field(default=50000, description="Maximum content length to return.")


class WebFetchTool(AgentTool):
    """Fetch content from a URL.

    Retrieves web page content and strips HTML to return readable text.
    Useful for reading documentation, API responses, etc.
    """

    name: str = "web_fetch"
    description: str = (
        "Fetch content from a URL. Returns the text content of the page. "
        "HTML is stripped to return readable text."
    )
    args_schema: Type[BaseModel] = WebFetchInput
    read_only: bool = True
    category: str = "web"

    async def _arun(self, url: str, max_length: int = 50000, **kwargs: Any) -> str:
        """Fetch URL content.

        Args:
            url: The URL to fetch.
            max_length: Max chars to return.

        Returns:
            Text content of the page.
        """
        try:
            import httpx
        except ImportError:
            return "Error: httpx is required for web fetching. Install with: pip install httpx"

        try:
            async with httpx.AsyncClient(
                follow_redirects=True,
                timeout=30.0,
                headers={"User-Agent": "TUI-Agent/0.1"},
            ) as client:
                response = await client.get(url)
                response.raise_for_status()

            content_type = response.headers.get("content-type", "")

            if "json" in content_type:
                text = response.text
            elif "html" in content_type:
                text = self._strip_html(response.text)
            else:
                text = response.text

            if len(text) > max_length:
                text = text[:max_length] + f"\n\n... [truncated at {max_length} chars]"

            return text if text.strip() else "(empty response)"

        except httpx.HTTPStatusError as e:
            return f"HTTP error {e.response.status_code}: {e}"
        except httpx.RequestError as e:
            return f"Request error: {e}"
        except Exception as e:
            return f"Error fetching URL: {e}"

    @staticmethod
    def _strip_html(html: str) -> str:
        """Strip HTML tags and clean up whitespace."""
        # Remove script and style blocks
        text = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL)
        text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL)
        # Remove HTML tags
        text = re.sub(r"<[^>]+>", " ", text)
        # Decode common entities
        text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        text = text.replace("&quot;", '"').replace("&#39;", "'").replace("&nbsp;", " ")
        # Collapse whitespace
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"\n\s*\n+", "\n\n", text)
        return text.strip()

    def _run(self, url: str, **kwargs: Any) -> str:
        import asyncio
        return asyncio.get_event_loop().run_until_complete(self._arun(url, **kwargs))
