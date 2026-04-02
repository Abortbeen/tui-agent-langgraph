"""Theme system for the TUI."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    """Color theme definition."""

    name: str
    background: str
    foreground: str
    accent: str
    error: str
    warning: str
    success: str
    muted: str
    border: str
    user_msg_bg: str
    assistant_msg_bg: str
    tool_msg_bg: str
    code_bg: str


DARK_THEME = Theme(
    name="dark",
    background="#1e1e2e",
    foreground="#cdd6f4",
    accent="#89b4fa",
    error="#f38ba8",
    warning="#fab387",
    success="#a6e3a1",
    muted="#6c7086",
    border="#45475a",
    user_msg_bg="#313244",
    assistant_msg_bg="#1e1e2e",
    tool_msg_bg="#181825",
    code_bg="#11111b",
)

LIGHT_THEME = Theme(
    name="light",
    background="#eff1f5",
    foreground="#4c4f69",
    accent="#1e66f5",
    error="#d20f39",
    warning="#df8e1d",
    success="#40a02b",
    muted="#9ca0b0",
    border="#bcc0cc",
    user_msg_bg="#e6e9ef",
    assistant_msg_bg="#eff1f5",
    tool_msg_bg="#dce0e8",
    code_bg="#ccd0da",
)

THEMES: dict[str, Theme] = {
    "dark": DARK_THEME,
    "light": LIGHT_THEME,
}


def get_theme(name: str = "dark") -> Theme:
    """Get a theme by name, defaulting to dark."""
    return THEMES.get(name, DARK_THEME)
