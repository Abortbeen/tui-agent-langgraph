"""Diff display widget for file edits."""

from __future__ import annotations

from textual.widgets import Static
from rich.syntax import Syntax
from rich.text import Text


class DiffView(Static):
    """Widget that displays file diffs with syntax highlighting."""

    DEFAULT_CSS = """
    DiffView {
        padding: 0 1;
        margin: 0 0 1 0;
    }
    """

    def __init__(self, diff_text: str = "", **kwargs) -> None:  # type: ignore[no-untyped-def]
        super().__init__(**kwargs)
        self._diff_text = diff_text

    def on_mount(self) -> None:
        if self._diff_text:
            self.show_diff(self._diff_text)

    def show_diff(self, diff_text: str) -> None:
        """Display a unified diff with color coding.

        Args:
            diff_text: Unified diff text.
        """
        self._diff_text = diff_text
        rendered = Syntax(diff_text, "diff", theme="monokai", line_numbers=True)
        self.update(rendered)

    @staticmethod
    def create_edit_diff(file_path: str, old_string: str, new_string: str) -> str:
        """Create a simple diff representation for a file edit.

        Args:
            file_path: Path to the edited file.
            old_string: Original text.
            new_string: Replacement text.

        Returns:
            Formatted diff string.
        """
        lines: list[str] = [f"--- a/{file_path}", f"+++ b/{file_path}", "@@"]

        for line in old_string.splitlines():
            lines.append(f"-{line}")
        for line in new_string.splitlines():
            lines.append(f"+{line}")

        return "\n".join(lines)
