"""Markdown rendering widget for the TUI."""

from __future__ import annotations

from textual.widgets import Static
from rich.markdown import Markdown as RichMarkdown


class MarkdownView(Static):
    """Widget that renders markdown content using Rich."""

    DEFAULT_CSS = """
    MarkdownView {
        padding: 0 1;
    }
    """

    def __init__(self, content: str = "", **kwargs) -> None:  # type: ignore[no-untyped-def]
        super().__init__(**kwargs)
        self._content = content

    def on_mount(self) -> None:
        """Render content on mount."""
        if self._content:
            self.update_content(self._content)

    def update_content(self, content: str) -> None:
        """Update the displayed markdown content.

        Args:
            content: Markdown text to render.
        """
        self._content = content
        rendered = RichMarkdown(content, code_theme="monokai")
        self.update(rendered)
