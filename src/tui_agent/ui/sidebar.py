"""File tree sidebar widget."""

from __future__ import annotations

import os
from pathlib import Path

from textual.widgets import DirectoryTree, Static


class FileTreeSidebar(Static):
    """Sidebar showing the file tree of the working directory."""

    DEFAULT_CSS = """
    FileTreeSidebar {
        width: 30;
        dock: left;
        border-right: tall #45475a;
        background: #181825;
        padding: 1;
    }
    FileTreeSidebar DirectoryTree {
        height: 1fr;
    }
    """

    def __init__(self, working_directory: str = ".", **kwargs) -> None:  # type: ignore[no-untyped-def]
        super().__init__(**kwargs)
        self._working_dir = os.path.expanduser(working_directory)

    def compose(self):  # type: ignore[no-untyped-def]
        """Compose the sidebar layout."""
        yield Static(f" [bold #89b4fa]Files[/]", markup=True)
        path = Path(self._working_dir)
        if path.is_dir():
            yield DirectoryTree(path)
        else:
            yield Static(f"[dim]Directory not found: {self._working_dir}[/dim]", markup=True)

    def refresh_tree(self, working_directory: str) -> None:
        """Refresh the tree with a new directory.

        Args:
            working_directory: New directory path.
        """
        self._working_dir = os.path.expanduser(working_directory)
        # Remove old tree and add new one
        for child in self.query("DirectoryTree"):
            child.remove()
        path = Path(self._working_dir)
        if path.is_dir():
            self.mount(DirectoryTree(path))
