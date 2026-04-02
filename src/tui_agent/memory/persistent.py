"""Persistent memory for project notes and learned preferences."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


class PersistentMemory:
    """File-backed persistent memory for project-specific notes.

    Stores key-value pairs in a JSON file, allowing the agent to
    remember project context across sessions.
    """

    def __init__(self, memory_dir: str | Path = "~/.tui-agent/memory") -> None:
        self._dir = Path(os.path.expanduser(str(memory_dir)))
        self._dir.mkdir(parents=True, exist_ok=True)

    def _project_file(self, project_id: str) -> Path:
        """Get the memory file path for a project."""
        safe_id = project_id.replace("/", "_").replace("\\", "_").strip("_")
        return self._dir / f"{safe_id}.json"

    def _load(self, project_id: str) -> dict[str, Any]:
        path = self._project_file(project_id)
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return {}
        return {}

    def _save(self, project_id: str, data: dict[str, Any]) -> None:
        path = self._project_file(project_id)
        path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

    def get(self, project_id: str, key: str, default: Any = None) -> Any:
        """Get a value from project memory.

        Args:
            project_id: Project identifier (usually working directory).
            key: Memory key.
            default: Default value if key not found.

        Returns:
            Stored value or default.
        """
        data = self._load(project_id)
        return data.get(key, default)

    def set(self, project_id: str, key: str, value: Any) -> None:
        """Set a value in project memory.

        Args:
            project_id: Project identifier.
            key: Memory key.
            value: Value to store (must be JSON-serializable).
        """
        data = self._load(project_id)
        data[key] = value
        self._save(project_id, data)

    def delete(self, project_id: str, key: str) -> bool:
        """Delete a key from project memory.

        Args:
            project_id: Project identifier.
            key: Memory key to delete.

        Returns:
            True if key existed and was deleted.
        """
        data = self._load(project_id)
        if key in data:
            del data[key]
            self._save(project_id, data)
            return True
        return False

    def list_keys(self, project_id: str) -> list[str]:
        """List all keys in project memory.

        Args:
            project_id: Project identifier.

        Returns:
            List of stored keys.
        """
        return list(self._load(project_id).keys())

    def add_note(self, project_id: str, note: str) -> None:
        """Append a note to the project's notes list.

        Args:
            project_id: Project identifier.
            note: Note text to add.
        """
        data = self._load(project_id)
        notes = data.get("_notes", [])
        notes.append(note)
        data["_notes"] = notes
        self._save(project_id, data)

    def get_notes(self, project_id: str) -> list[str]:
        """Get all notes for a project.

        Args:
            project_id: Project identifier.

        Returns:
            List of note strings.
        """
        data = self._load(project_id)
        return data.get("_notes", [])
