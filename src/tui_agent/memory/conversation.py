"""Conversation state management with LangGraph checkpointing."""

from __future__ import annotations

import uuid
from typing import Any

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage


class ConversationManager:
    """Manages conversation state and thread IDs for LangGraph checkpointing.

    Each conversation gets a unique thread_id. The checkpointer handles
    actual state persistence; this class manages the thread lifecycle.
    """

    def __init__(self) -> None:
        self._thread_id: str = str(uuid.uuid4())
        self._turn_count: int = 0

    @property
    def thread_id(self) -> str:
        """Current conversation thread ID."""
        return self._thread_id

    @property
    def turn_count(self) -> int:
        """Number of user turns in this conversation."""
        return self._turn_count

    def new_thread(self) -> str:
        """Start a new conversation thread.

        Returns:
            The new thread ID.
        """
        self._thread_id = str(uuid.uuid4())
        self._turn_count = 0
        return self._thread_id

    def resume_thread(self, thread_id: str) -> None:
        """Resume an existing conversation thread.

        Args:
            thread_id: Thread ID to resume.
        """
        self._thread_id = thread_id

    def increment_turn(self) -> int:
        """Increment and return the turn count.

        Returns:
            Updated turn count.
        """
        self._turn_count += 1
        return self._turn_count

    def get_config(self) -> dict[str, Any]:
        """Get LangGraph config for the current thread.

        Returns:
            Config dict with thread_id.
        """
        return {"configurable": {"thread_id": self._thread_id}}

    @staticmethod
    def summarize_messages(messages: list[BaseMessage], keep_recent: int = 10) -> list[BaseMessage]:
        """Create a condensed version of the message history.

        Keeps the system message and the most recent N messages,
        replacing older messages with a summary placeholder.

        Args:
            messages: Full message history.
            keep_recent: Number of recent messages to keep verbatim.

        Returns:
            Condensed message list.
        """
        if len(messages) <= keep_recent + 1:
            return messages

        # Keep system message if present
        system_msgs = [m for m in messages if isinstance(m, SystemMessage)]
        non_system = [m for m in messages if not isinstance(m, SystemMessage)]

        if len(non_system) <= keep_recent:
            return messages

        old_messages = non_system[:-keep_recent]
        recent_messages = non_system[-keep_recent:]

        # Create summary of old messages
        summary_parts: list[str] = []
        for msg in old_messages:
            if isinstance(msg, HumanMessage):
                content = str(msg.content)[:100]
                summary_parts.append(f"User: {content}")
            elif isinstance(msg, AIMessage):
                content = str(msg.content)[:100]
                summary_parts.append(f"Assistant: {content}")

        summary_text = (
            "[Earlier conversation summary]\n" + "\n".join(summary_parts[-20:])
        )
        summary_msg = SystemMessage(content=summary_text)

        return system_msgs + [summary_msg] + recent_messages
