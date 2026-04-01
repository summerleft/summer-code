from typing import Optional, Tuple, List, Dict, Any


# Registration pattern similar to task tool
_compact_handler = None


def run_compact() -> str:
    """
    Manually trigger conversation compaction.
    Note: This tool needs access to the messages list, which will be
    handled via registration pattern similar to the task tool.
    """
    if _compact_handler is None:
        return "Compact handler not registered"
    return _compact_handler()


COMPACT_TOOL = {
    "name": "compact",
    "description": "Manually compact the conversation history to save context window space.",
    "input_schema": {
        "type": "object",
        "properties": {},
    },
}


def register_compact_handler(handler):
    """Register the actual compact handler that has access to messages."""
    global _compact_handler
    _compact_handler = handler


def get_compact_handler():
    """Get the registered compact handler."""
    return _compact_handler
