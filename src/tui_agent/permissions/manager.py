"""Tool permission management system."""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


class PermissionManager:
    """Manages permissions for tool execution.

    Tools are classified into permission tiers:
    - auto_approve: Read-only tools (file_read, glob, grep)
    - prompt: Write/execute tools require user confirmation
    - deny: Blocked tools/patterns

    The TUI integrates with this to show permission prompts.
    """

    # Tools that are always safe to auto-approve
    AUTO_APPROVE_TOOLS = frozenset({
        "file_read",
        "glob",
        "grep",
        "web_fetch",
        "web_search",
    })

    # Tools that always need explicit approval
    ALWAYS_PROMPT_TOOLS = frozenset({
        "bash",
        "file_write",
        "file_edit",
    })

    def __init__(self) -> None:
        self._session_approvals: set[str] = set()
        self._denied_patterns: set[str] = set()

    def is_auto_approved(self, tool_name: str, args: dict[str, Any] | None = None) -> bool:
        """Check if a tool call is auto-approved.

        Args:
            tool_name: Name of the tool.
            args: Tool arguments (used for fine-grained checks).

        Returns:
            True if the tool call can proceed without user confirmation.
        """
        if tool_name in self.AUTO_APPROVE_TOOLS:
            return True

        # Check session-level approvals
        if tool_name in self._session_approvals:
            return True

        # Check for safe bash commands
        if tool_name == "bash" and args:
            command = args.get("command", "")
            if self._is_safe_bash_command(command):
                return True

        return False

    def approve_for_session(self, tool_name: str) -> None:
        """Auto-approve a tool for the rest of the session.

        Args:
            tool_name: Tool to approve.
        """
        self._session_approvals.add(tool_name)
        logger.info("Auto-approved tool for session: %s", tool_name)

    def deny_pattern(self, pattern: str) -> None:
        """Add a denied command pattern.

        Args:
            pattern: Pattern to deny (substring match).
        """
        self._denied_patterns.add(pattern)

    def is_denied(self, tool_name: str, args: dict[str, Any] | None = None) -> bool:
        """Check if a tool call is explicitly denied.

        Args:
            tool_name: Tool name.
            args: Tool arguments.

        Returns:
            True if the call should be blocked.
        """
        if tool_name == "bash" and args:
            command = args.get("command", "")
            for pattern in self._denied_patterns:
                if pattern in command:
                    return True

            # Always deny dangerous commands
            dangerous = ["rm -rf /", "mkfs", "> /dev/sd", "dd if="]
            for d in dangerous:
                if d in command:
                    return True

        return False

    @staticmethod
    def _is_safe_bash_command(command: str) -> bool:
        """Check if a bash command is safe to auto-approve.

        Args:
            command: Shell command string.

        Returns:
            True if the command is read-only / safe.
        """
        safe_prefixes = [
            "git status", "git log", "git diff", "git branch",
            "ls", "pwd", "cat ", "head ", "tail ", "wc ",
            "find ", "grep ", "rg ", "which ", "echo ",
            "python --version", "node --version", "npm --version",
        ]
        command = command.strip()
        return any(command.startswith(prefix) for prefix in safe_prefixes)

    def format_permission_request(self, tool_name: str, args: dict[str, Any]) -> str:
        """Format a human-readable permission request.

        Args:
            tool_name: Tool name.
            args: Tool arguments.

        Returns:
            Formatted permission request string.
        """
        lines = [f"Permission needed for: {tool_name}"]

        if tool_name == "bash":
            lines.append(f"  Command: {args.get('command', '')}")
            lines.append(f"  Directory: {args.get('working_directory', '.')}")
        elif tool_name == "file_write":
            lines.append(f"  File: {args.get('file_path', '')}")
            content = args.get("content", "")
            lines.append(f"  Size: {len(content)} chars")
        elif tool_name == "file_edit":
            lines.append(f"  File: {args.get('file_path', '')}")
            lines.append(f"  Replace: {args.get('old_string', '')[:80]!r}")
            lines.append(f"  With: {args.get('new_string', '')[:80]!r}")

        lines.append("\n[y]es / [n]o / [a]lways for this tool")
        return "\n".join(lines)
