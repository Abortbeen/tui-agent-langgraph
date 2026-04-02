"""Conditional edges for the agent graph."""

from __future__ import annotations

from typing import Literal

from tui_agent.graph.state import AgentState

MAX_ITERATIONS = 50


def should_use_tools(state: AgentState) -> Literal["check_permissions", "respond"]:
    """Decide whether the LLM wants to use tools or respond directly.

    After the think node, check if the LLM produced any tool calls.
    If yes, route to permission checking. If no, route to respond.

    Args:
        state: Current agent state.

    Returns:
        Next node name: 'check_permissions' or 'respond'.
    """
    tool_calls = state.get("tool_calls", [])
    iteration_count = state.get("iteration_count", 0)

    # Safety: prevent infinite loops
    if iteration_count >= MAX_ITERATIONS:
        return "respond"

    if tool_calls:
        return "check_permissions"

    return "respond"


def check_permissions_edge(state: AgentState) -> Literal["act", "wait_for_permission"]:
    """Check if all pending tool calls are auto-approved.

    Examines each tool call and determines whether it requires explicit
    user permission. Read-only tools are typically auto-approved.

    Args:
        state: Current agent state.

    Returns:
        Next node name: 'act' if all approved, 'wait_for_permission' if any need approval.
    """
    permission_pending = state.get("permission_pending")
    if permission_pending is not None:
        # There's a pending permission request - wait
        return "wait_for_permission"

    # All permissions resolved
    return "act"


def after_observe(state: AgentState) -> Literal["think", "respond"]:
    """After observing tool results, decide whether to continue the loop.

    Routes back to think if there are more steps to take, or to respond
    if we've hit the iteration limit.

    Args:
        state: Current agent state.

    Returns:
        Next node name: 'think' to continue loop, 'respond' to finish.
    """
    iteration_count = state.get("iteration_count", 0)

    if iteration_count >= MAX_ITERATIONS:
        return "respond"

    return "think"
