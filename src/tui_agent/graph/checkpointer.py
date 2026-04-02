"""SQLite checkpointer for session persistence."""

from __future__ import annotations

import logging
from pathlib import Path

from langgraph.checkpoint.memory import MemorySaver

logger = logging.getLogger(__name__)


async def create_checkpointer(
    db_path: str | Path | None = None,
) -> MemorySaver:
    """Create a checkpointer for graph state persistence.

    Uses MemorySaver as the default checkpointer. For production use
    with persistence across restarts, this can be swapped to
    langgraph-checkpoint-sqlite or langgraph-checkpoint-postgres.

    Args:
        db_path: Path to SQLite database file. Currently unused with
                 MemorySaver but reserved for future SQLite backend.

    Returns:
        A configured checkpointer instance.
    """
    # MemorySaver works in-process and is the simplest option.
    # For true persistence, install langgraph-checkpoint-sqlite and use:
    #   from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
    #   return AsyncSqliteSaver.from_conn_string(str(db_path))
    logger.info("Using in-memory checkpointer (MemorySaver)")
    return MemorySaver()


def get_thread_config(thread_id: str) -> dict:
    """Build a LangGraph config dict with the given thread ID.

    Args:
        thread_id: Unique session/thread identifier.

    Returns:
        Config dict suitable for passing to graph.ainvoke / graph.astream_events.
    """
    return {"configurable": {"thread_id": thread_id}}
