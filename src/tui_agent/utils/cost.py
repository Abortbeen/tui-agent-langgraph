"""Cost tracking utilities."""

from __future__ import annotations

# Pricing per 1M tokens: {model: (input_price, output_price)}
MODEL_PRICING: dict[str, tuple[float, float]] = {
    "claude-opus-4-6": (15.0, 75.0),
    "claude-opus-4-20250514": (15.0, 75.0),
    "claude-sonnet-4-20250514": (3.0, 15.0),
    "claude-3-5-sonnet-20241022": (3.0, 15.0),
    "claude-3-haiku-20240307": (0.25, 1.25),
    "claude-3-opus-20240229": (15.0, 75.0),
    "gpt-4o": (2.50, 10.0),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4-turbo": (10.0, 30.0),
    "gpt-3.5-turbo": (0.50, 1.50),
    "gemini-2.0-flash": (0.075, 0.30),
    "gemini-1.5-pro": (1.25, 5.0),
    "gemini-1.5-flash": (0.075, 0.30),
}


def calculate_cost(
    model: str,
    input_tokens: int,
    output_tokens: int,
) -> float:
    """Calculate the cost for a model invocation.

    Args:
        model: Model identifier.
        input_tokens: Number of input tokens.
        output_tokens: Number of output tokens.

    Returns:
        Cost in USD.
    """
    pricing = MODEL_PRICING.get(model, (0.0, 0.0))
    input_cost = (input_tokens / 1_000_000) * pricing[0]
    output_cost = (output_tokens / 1_000_000) * pricing[1]
    return input_cost + output_cost


def format_cost(cost: float) -> str:
    """Format a cost value for display.

    Args:
        cost: Cost in USD.

    Returns:
        Formatted string like '$0.0042'.
    """
    if cost < 0.01:
        return f"${cost:.4f}"
    return f"${cost:.2f}"


def format_cost_summary(
    model: str,
    total_tokens: int,
    total_cost: float,
    turn_tokens: int = 0,
    turn_cost: float = 0.0,
) -> str:
    """Format a complete cost summary.

    Args:
        model: Current model name.
        total_tokens: Total session tokens.
        total_cost: Total session cost.
        turn_tokens: Current turn tokens.
        turn_cost: Current turn cost.

    Returns:
        Formatted multi-line summary.
    """
    lines = [
        "# Cost Summary",
        "",
        f"  Model:          {model}",
        f"  Session tokens: {total_tokens:,}",
        f"  Session cost:   {format_cost(total_cost)}",
    ]

    if turn_tokens > 0:
        lines.extend([
            f"  Turn tokens:    {turn_tokens:,}",
            f"  Turn cost:      {format_cost(turn_cost)}",
        ])

    pricing = MODEL_PRICING.get(model)
    if pricing:
        lines.extend([
            "",
            f"  Pricing ({model}):",
            f"    Input:  ${pricing[0]:.3f} / 1M tokens",
            f"    Output: ${pricing[1]:.3f} / 1M tokens",
        ])

    return "\n".join(lines)
