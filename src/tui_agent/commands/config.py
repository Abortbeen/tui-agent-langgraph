"""Config command."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry


async def handle_config(args: str, context: Any) -> str:
    """View or update configuration settings."""
    from tui_agent.config import Config

    if hasattr(context, "config"):
        cfg = context.config
    else:
        cfg = Config.load()

    if not args.strip():
        lines = ["# Current Configuration\n"]
        for key, value in sorted(cfg.__dict__.items()):
            if "api_key" in key:
                display = "***" if value else "(not set)"
            else:
                display = repr(value)
            lines.append(f"  {key}: {display}")
        return "\n".join(lines)

    # Parse key=value
    parts = args.strip().split("=", 1)
    if len(parts) != 2:
        return "Usage: /config <key>=<value>"

    key, value = parts[0].strip(), parts[1].strip()

    if not hasattr(cfg, key):
        return f"Unknown config key: {key}"

    if "api_key" in key:
        return "API keys cannot be set via /config. Use environment variables."

    current = getattr(cfg, key)
    try:
        if isinstance(current, bool):
            setattr(cfg, key, value.lower() in ("true", "1", "yes"))
        elif isinstance(current, int):
            setattr(cfg, key, int(value))
        elif isinstance(current, float):
            setattr(cfg, key, float(value))
        else:
            setattr(cfg, key, value)
    except (ValueError, TypeError) as e:
        return f"Invalid value for {key}: {e}"

    cfg.save()
    return f"Set {key} = {getattr(cfg, key)!r}"


def register(registry: CommandRegistry) -> None:
    registry.register("config", handle_config, description="View or update config", usage="[key=value]")
