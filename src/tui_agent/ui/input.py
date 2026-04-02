"""User input widget with slash command support."""

from __future__ import annotations

from textual import events
from textual.message import Message
from textual.widgets import Input


class UserInput(Input):
    """Input widget with slash command detection and history."""

    DEFAULT_CSS = """
    UserInput {
        dock: bottom;
        margin: 0 1;
        height: 3;
        border: tall #45475a;
    }
    UserInput:focus {
        border: tall #89b4fa;
    }
    """

    class Submitted(Message):
        """Message emitted when user submits input."""

        def __init__(self, value: str, is_command: bool = False) -> None:
            super().__init__()
            self.value = value
            self.is_command = is_command

    def __init__(self, **kwargs) -> None:  # type: ignore[no-untyped-def]
        super().__init__(
            placeholder="Type a message or /command...",
            **kwargs,
        )
        self._history: list[str] = []
        self._history_index: int = -1

    async def _on_key(self, event: events.Key) -> None:
        """Handle key events for history navigation."""
        if event.key == "up" and self._history:
            event.prevent_default()
            if self._history_index < len(self._history) - 1:
                self._history_index += 1
                self.value = self._history[self._history_index]
                self.cursor_position = len(self.value)

        elif event.key == "down":
            event.prevent_default()
            if self._history_index > 0:
                self._history_index -= 1
                self.value = self._history[self._history_index]
                self.cursor_position = len(self.value)
            elif self._history_index == 0:
                self._history_index = -1
                self.value = ""

        elif event.key == "enter":
            text = self.value.strip()
            if text:
                self._history.insert(0, text)
                if len(self._history) > 100:
                    self._history = self._history[:100]
                self._history_index = -1

                is_command = text.startswith("/")
                self.post_message(self.Submitted(text, is_command))
                self.value = ""
