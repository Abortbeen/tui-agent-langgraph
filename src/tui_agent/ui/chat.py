"""Chat message display widget."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.widgets import Static
from rich.markdown import Markdown as RichMarkdown
from rich.text import Text


class MessageWidget(Static):
    """Single chat message display."""

    DEFAULT_CSS = """
    MessageWidget {
        padding: 1 2;
        margin: 0 0 1 0;
        width: 100%;
    }
    MessageWidget.user {
        background: #313244;
        border-left: thick #89b4fa;
    }
    MessageWidget.assistant {
        background: #1e1e2e;
        border-left: thick #a6e3a1;
    }
    MessageWidget.tool {
        background: #181825;
        border-left: thick #fab387;
    }
    MessageWidget.error {
        background: #1e1e2e;
        border-left: thick #f38ba8;
    }
    """

    def __init__(
        self,
        content: str,
        role: str = "assistant",
        tool_name: str = "",
        **kwargs,  # type: ignore[no-untyped-def]
    ) -> None:
        super().__init__(**kwargs)
        self._content = content
        self._role = role
        self._tool_name = tool_name
        self.add_class(role)

    def on_mount(self) -> None:
        """Render the message content."""
        if self._role == "user":
            label = Text("You", style="bold #89b4fa")
            self.update(Text.assemble(label, "\n", self._content))
        elif self._role == "tool":
            label = Text(f"Tool: {self._tool_name}", style="bold #fab387")
            # Show tool output as code
            content = self._content
            if len(content) > 2000:
                content = content[:2000] + "\n... (truncated)"
            self.update(Text.assemble(label, "\n", content))
        elif self._role == "error":
            label = Text("Error", style="bold #f38ba8")
            self.update(Text.assemble(label, "\n", self._content))
        else:
            label = Text("Assistant", style="bold #a6e3a1")
            try:
                rendered = RichMarkdown(self._content, code_theme="monokai")
                from rich.console import Group
                self.update(Group(label, rendered))
            except Exception:
                self.update(Text.assemble(label, "\n", self._content))


class StreamingMessageWidget(Static):
    """Widget for streaming assistant responses token by token."""

    DEFAULT_CSS = """
    StreamingMessageWidget {
        padding: 1 2;
        margin: 0 0 1 0;
        width: 100%;
        background: #1e1e2e;
        border-left: thick #a6e3a1;
    }
    """

    def __init__(self, **kwargs) -> None:  # type: ignore[no-untyped-def]
        super().__init__(**kwargs)
        self._chunks: list[str] = []

    def append_token(self, token: str) -> None:
        """Append a streaming token to the display.

        Args:
            token: Text token to append.
        """
        self._chunks.append(token)
        full_text = "".join(self._chunks)
        label = Text("Assistant", style="bold #a6e3a1")
        self.update(Text.assemble(label, "\n", full_text))

    def finalize(self) -> str:
        """Finalize streaming and return complete text.

        Returns:
            The complete assembled text.
        """
        return "".join(self._chunks)


class ChatDisplay(VerticalScroll):
    """Scrollable container for chat messages."""

    DEFAULT_CSS = """
    ChatDisplay {
        height: 1fr;
        padding: 1;
    }
    """

    def add_user_message(self, content: str) -> None:
        """Add a user message to the display.

        Args:
            content: User message text.
        """
        widget = MessageWidget(content, role="user")
        self.mount(widget)
        self.scroll_end(animate=False)

    def add_assistant_message(self, content: str) -> None:
        """Add an assistant message to the display.

        Args:
            content: Assistant message text (markdown).
        """
        widget = MessageWidget(content, role="assistant")
        self.mount(widget)
        self.scroll_end(animate=False)

    def add_tool_message(self, tool_name: str, content: str) -> None:
        """Add a tool result message.

        Args:
            tool_name: Name of the tool that produced the result.
            content: Tool output text.
        """
        widget = MessageWidget(content, role="tool", tool_name=tool_name)
        self.mount(widget)
        self.scroll_end(animate=False)

    def add_error_message(self, content: str) -> None:
        """Add an error message.

        Args:
            content: Error description.
        """
        widget = MessageWidget(content, role="error")
        self.mount(widget)
        self.scroll_end(animate=False)

    def start_streaming(self) -> StreamingMessageWidget:
        """Start a new streaming message.

        Returns:
            The streaming widget to call append_token on.
        """
        widget = StreamingMessageWidget()
        self.mount(widget)
        self.scroll_end(animate=False)
        return widget

    def clear_messages(self) -> None:
        """Remove all messages from the display."""
        self.remove_children()
