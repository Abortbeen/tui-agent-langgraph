"""Status bar widget showing model, tokens, cost, and working directory."""

from __future__ import annotations

from textual.widgets import Static


class StatusBar(Static):
    """Bottom status bar displaying agent state information."""

    DEFAULT_CSS = """
    StatusBar {
        dock: bottom;
        height: 1;
        background: #313244;
        color: #cdd6f4;
        padding: 0 2;
    }
    """

    def __init__(self, **kwargs) -> None:  # type: ignore[no-untyped-def]
        super().__init__(**kwargs)
        self._model = "claude-sonnet-4-20250514"
        self._provider = "anthropic"
        self._tokens = 0
        self._cost = 0.0
        self._working_dir = "."
        self._status = "Ready"

    def on_mount(self) -> None:
        self._render()

    def _render(self) -> None:
        """Re-render the status bar content."""
        parts = [
            f"[bold #89b4fa]{self._provider}:{self._model}[/]",
            f"[#a6e3a1]Tokens: {self._tokens:,}[/]",
            f"[#fab387]Cost: ${self._cost:.4f}[/]",
            f"[#cdd6f4]{self._working_dir}[/]",
            f"[dim]{self._status}[/]",
        ]
        self.update(" │ ".join(parts))

    def set_model(self, provider: str, model: str) -> None:
        """Update displayed model info."""
        self._provider = provider
        self._model = model
        self._render()

    def set_tokens(self, tokens: int) -> None:
        """Update token count."""
        self._tokens = tokens
        self._render()

    def set_cost(self, cost: float) -> None:
        """Update cost display."""
        self._cost = cost
        self._render()

    def set_working_dir(self, path: str) -> None:
        """Update working directory display."""
        self._working_dir = path
        self._render()

    def set_status(self, status: str) -> None:
        """Update status text."""
        self._status = status
        self._render()

    def update_from_state(
        self,
        model: str = "",
        provider: str = "",
        tokens: int = 0,
        cost: float = 0.0,
        working_dir: str = "",
        status: str = "",
    ) -> None:
        """Bulk update all status fields.

        Args:
            model: Model name.
            provider: Provider name.
            tokens: Total token count.
            cost: Total cost.
            working_dir: Working directory.
            status: Status message.
        """
        if model:
            self._model = model
        if provider:
            self._provider = provider
        if tokens:
            self._tokens = tokens
        if cost:
            self._cost = cost
        if working_dir:
            self._working_dir = working_dir
        if status:
            self._status = status
        self._render()
