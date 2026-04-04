from typing import Any, Dict, Optional

from core.background import background_manager, BackgroundTaskStatus


def background_run(tool_name: str, kwargs: Optional[Dict[str, Any]] = None) -> str:
    """Run a tool in the background."""
    if kwargs is None:
        kwargs = {}
    return background_manager.run(tool_name, **kwargs)


def background_list() -> str:
    """List all background tasks."""
    tasks = background_manager.list_tasks()
    if not tasks:
        return "No background tasks"

    lines = ["Background tasks:"]
    for task_id, task in sorted(tasks.items(), key=lambda x: int(x[0])):
        status_icon = {
            BackgroundTaskStatus.PENDING: "⏳",
            BackgroundTaskStatus.RUNNING: "●",
            BackgroundTaskStatus.COMPLETED: "✓",
            BackgroundTaskStatus.FAILED: "✗",
        }[task.status]
        lines.append(f"  {status_icon} #{task.id} [{task.status.value}] {task.tool_name}")
        if task.result:
            lines.append(f"      Result: {task.result[:100]}..." if len(task.result) > 100 else f"      Result: {task.result}")
        if task.error:
            lines.append(f"      Error: {task.error}")

    return "\n".join(lines)


def background_get(task_id: str) -> str:
    """Get details of a specific background task."""
    task = background_manager.get_task(task_id)
    if not task:
        return f"Error: Background task #{task_id} not found"

    lines = [
        f"Background task #{task.id}: {task.tool_name}",
        f"Status: {task.status.value}",
        f"Created: {task.created_at}",
    ]
    if task.started_at:
        lines.append(f"Started: {task.started_at}")
    if task.completed_at:
        lines.append(f"Completed: {task.completed_at}")
    if task.kwargs:
        lines.append(f"Args: {task.kwargs}")
    if task.result:
        lines.append(f"Result: {task.result}")
    if task.error:
        lines.append(f"Error: {task.error}")

    return "\n".join(lines)


BACKGROUND_RUN_TOOL = {
    "name": "background_run",
    "description": "Run a tool in the background. Returns immediately, task runs in daemon thread.",
    "input_schema": {
        "type": "object",
        "properties": {
            "tool_name": {"type": "string", "description": "Name of the tool to run (e.g., 'bash')"},
            "kwargs": {"type": "object", "description": "Arguments to pass to the tool (e.g., {\"command\": \"npm install\"})"},
        },
        "required": ["tool_name"],
    },
}

BACKGROUND_LIST_TOOL = {
    "name": "background_list",
    "description": "List all background tasks with their status.",
    "input_schema": {
        "type": "object",
        "properties": {},
    },
}

BACKGROUND_GET_TOOL = {
    "name": "background_get",
    "description": "Get detailed information about a specific background task.",
    "input_schema": {
        "type": "object",
        "properties": {
            "task_id": {"type": "string", "description": "ID of the background task (required)"},
        },
        "required": ["task_id"],
    },
}
