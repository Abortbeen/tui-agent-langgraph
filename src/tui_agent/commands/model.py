"""Model switching command."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from tui_agent.commands.registry import CommandRegistry


async def handle_model(args: str, context: Any) -> str:
    """Switch the active model or list available models."""
    from tui_agent.llm.registry import get_provider_registry

    registry = get_provider_registry()

    if not args.strip():
        lines = ["# Available Models\n"]
        for provider in registry.list_available_providers():
            lines.append(f"  [{provider.display_name}]")
            for model in provider.list_models():
                lines.append(f"    {model}")
        lines.append("\nUsage: /model <model-name> or /model <provider>:<model>")
        return "\n".join(lines)

    model_str = args.strip()

    # Check for provider:model format
    if ":" in model_str:
        provider_name, model_name = model_str.split(":", 1)
        provider = registry.get_provider(provider_name)
        if provider is None:
            return f"Unknown provider: {provider_name}"
        if not provider.is_available():
            return f"Provider {provider_name} is not configured (missing API key?)."
    else:
        model_name = model_str
        provider = registry.find_provider_for_model(model_name)
        if provider is None:
            return f"No available provider found for model: {model_name}"
        provider_name = provider.name

    # Update context (the app will read these)
    if hasattr(context, "set_model"):
        context.set_model(provider_name, model_name)

    return f"Switched to {provider_name}:{model_name}"


def register(registry: CommandRegistry) -> None:
    registry.register(
        "model",
        handle_model,
        description="Switch model or list available models",
        usage="<provider:model>",
    )
