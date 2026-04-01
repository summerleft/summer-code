# Global handler for task tool, set by main.py to avoid circular import
_task_handler = None


def register_task_handler(handler):
    """Register the task handler function from main.py."""
    global _task_handler
    _task_handler = handler


def run_task(description: str) -> str:
    """Run a subagent task using the registered handler."""
    if _task_handler is None:
        return "Error: Subagent not initialized"
    return _task_handler(description)


TASK_TOOL = {
    "name": "task",
    "description": "Spawn a subagent with fresh context. It shares the filesystem but not conversation history.",
    "input_schema": {
        "type": "object",
        "properties": {
            "description": {
                "type": "string",
                "description": "Complete task description for the subagent"
            }
        },
        "required": ["description"],
    },
}
