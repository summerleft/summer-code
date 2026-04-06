import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from config import APPDIR, WORK_DIR_HASH
from models.task import Task, TaskStatus

# Tasks are stored per-workspace using a hash of the working directory
TASKS_ROOT = APPDIR / ".tasks"
TASKS_ROOT.mkdir(exist_ok=True)
WORKSPACE_TASKS_ROOT = TASKS_ROOT / WORK_DIR_HASH
WORKSPACE_TASKS_ROOT.mkdir(exist_ok=True)

# Current session tasks live here
TASKS_DIR = WORKSPACE_TASKS_ROOT / "current"
TASKS_DIR.mkdir(exist_ok=True)


def archive_old_tasks() -> Optional[Path]:
    """
    Archive current session tasks to a timestamped directory.
    Returns the archive path if tasks were archived, None otherwise.
    """
    # Check if there are any task files to archive
    task_files = list(TASKS_DIR.glob("*.json"))
    if not task_files:
        return None

    # Create archive directory with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_dir = WORKSPACE_TASKS_ROOT / f"archive_{timestamp}"
    archive_dir.mkdir(exist_ok=True)

    # Move all task files to archive
    for task_file in task_files:
        shutil.move(str(task_file), str(archive_dir / task_file.name))

    return archive_dir


def list_archives() -> List[Path]:
    """List all archived task sessions."""
    archives = []
    for item in WORKSPACE_TASKS_ROOT.iterdir():
        if item.is_dir() and item.name.startswith("archive_"):
            archives.append(item)
    return sorted(archives, reverse=True)


def restore_archive(archive_dir: Path) -> bool:
    """Restore tasks from an archive directory to current session."""
    if not archive_dir.exists():
        return False

    # Clear current tasks first
    for task_file in TASKS_DIR.glob("*.json"):
        task_file.unlink()

    # Copy archived tasks
    for task_file in archive_dir.glob("*.json"):
        shutil.copy(str(task_file), str(TASKS_DIR / task_file.name))

    return True


def _get_next_id() -> str:
    """Get next task ID by scanning existing files."""
    max_id = 0
    for filepath in TASKS_DIR.glob("*.json"):
        try:
            task_id = int(filepath.stem)
            if task_id > max_id:
                max_id = task_id
        except ValueError:
            continue
    return str(max_id + 1)


def _get_task_path(task_id: str) -> Path:
    """Get the file path for a task."""
    return TASKS_DIR / f"{task_id}.json"


def _save_task(task: Task) -> None:
    """Save a task to disk."""
    task.updated_at = datetime.utcnow().isoformat()
    filepath = _get_task_path(task.id)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(task.to_dict(), f, ensure_ascii=False, indent=2)


def _load_task(task_id: str) -> Optional[Task]:
    """Load a task from disk."""
    filepath = _get_task_path(task_id)
    if not filepath.exists():
        return None
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    return Task.from_dict(data)


def _load_all_tasks() -> Dict[str, Task]:
    """Load all tasks from disk."""
    tasks = {}
    for filepath in TASKS_DIR.glob("*.json"):
        task = _load_task(filepath.stem)
        if task:
            tasks[task.id] = task
    return tasks


def _recalculate_task_states() -> None:
    """Recalculate task states based on blocked_by dependencies."""
    tasks = _load_all_tasks()
    completed_ids = {t.id for t in tasks.values() if t.status == TaskStatus.COMPLETED}

    for task in tasks.values():
        if task.status == TaskStatus.COMPLETED:
            continue

        # Check if all dependencies are completed
        all_deps_completed = all(dep_id in completed_ids for dep_id in task.blocked_by)

        if task.status == TaskStatus.BLOCKED and all_deps_completed:
            # Unblock the task
            task.status = TaskStatus.PENDING
            _save_task(task)
        elif task.status == TaskStatus.PENDING and not all_deps_completed:
            # Block the task if dependencies are not met
            task.status = TaskStatus.BLOCKED
            _save_task(task)


def create_task(subject: str, description: str = "", blocked_by: Optional[List[str]] = None) -> str:
    """Create a new task."""
    task_id = _get_next_id()

    # Validate blocked_by tasks exist
    if blocked_by:
        for dep_id in blocked_by:
            if not _load_task(dep_id):
                dep_task = _load_task(dep_id)
                dep_name = dep_task.subject if dep_task else dep_id
                return f"Error: Dependency task '{dep_name}' does not exist"

    status = TaskStatus.PENDING
    if blocked_by:
        # Check if any dependencies are not completed
        tasks = _load_all_tasks()
        completed_ids = {t.id for t in tasks.values() if t.status == TaskStatus.COMPLETED}
        if not all(dep_id in completed_ids for dep_id in blocked_by):
            status = TaskStatus.BLOCKED

    task = Task(
        id=task_id,
        subject=subject,
        description=description,
        status=status,
        blocked_by=blocked_by or [],
    )
    _save_task(task)
    return f"Created task (id={task.id}): {subject}\n\n{get_task_summary()}"


def update_task(task_id: str, subject: Optional[str] = None, description: Optional[str] = None,
                status: Optional[str] = None, blocked_by: Optional[List[str]] = None) -> str:
    """Update a task."""
    task = _load_task(task_id)
    if not task:
        return f"Error: Task not found"

    task_name = task.subject
    if subject is not None:
        task.subject = subject
    if description is not None:
        task.description = description
    if status is not None:
        task.status = TaskStatus(status)
    if blocked_by is not None:
        # Validate blocked_by tasks exist
        for dep_id in blocked_by:
            dep_task = _load_task(dep_id)
            if not dep_task:
                dep_name = dep_task.subject if dep_task else dep_id
                return f"Error: Dependency task '{dep_name}' does not exist"
        task.blocked_by = blocked_by

    _save_task(task)

    # If task was completed, recalculate states for other tasks
    if status == "completed":
        _recalculate_task_states()

    return f"Updated task (id={task_id}): {task_name}\n\n{get_task_summary()}"


def get_task(task_id: str) -> str:
    """Get a single task (for agent internal use)."""
    task = _load_task(task_id)
    if not task:
        return f"Error: Task not found"

    lines = [f"Task: {task.subject}", f"Status: {task.status.value}"]
    if task.description:
        lines.append(f"Description: {task.description}")
    if task.blocked_by:
        dep_tasks = [_load_task(id) for id in task.blocked_by]
        dep_names = [t.subject for t in dep_tasks if t]
        lines.append(f"Blocked by: {', '.join(dep_names)}")
    lines.append(f"Created: {task.created_at}")
    lines.append(f"Updated: {task.updated_at}")

    # Show tasks that are blocked by this one
    all_tasks = _load_all_tasks()
    blocked_tasks = [t for t in all_tasks.values() if task.id in t.blocked_by]
    if blocked_tasks:
        lines.append(f"Blocks: {', '.join(t.subject for t in blocked_tasks)}")

    return "\n".join(lines)


def list_tasks() -> str:
    """List all tasks."""
    return get_task_summary()


def get_task_summary() -> str:
    """Get a formatted summary of all tasks."""
    tasks = _load_all_tasks()
    if not tasks:
        return "📋 No tasks (use '/task restore' to recover old tasks)"

    # Sort by ID
    sorted_tasks = sorted(tasks.values(), key=lambda t: int(t.id))

    by_status = {
        TaskStatus.IN_PROGRESS: [],
        TaskStatus.PENDING: [],
        TaskStatus.BLOCKED: [],
        TaskStatus.COMPLETED: [],
    }
    for task in sorted_tasks:
        by_status[task.status].append(task)

    lines = ["╔══════════════════════════════════════╗",
             "║           Task Summary                 ║",
             "╚══════════════════════════════════════╝"]

    icons = {
        TaskStatus.IN_PROGRESS: "●",
        TaskStatus.PENDING: "○",
        TaskStatus.BLOCKED: "⛔",
        TaskStatus.COMPLETED: "✓",
    }

    if by_status[TaskStatus.IN_PROGRESS]:
        lines.append("\n📌 In Progress:")
        for task in by_status[TaskStatus.IN_PROGRESS]:
            lines.append(f"   {icons[task.status]} {task.subject}")
            if task.description:
                lines.append(f"      {task.description}")
            if task.blocked_by:
                dep_tasks = [_load_task(id) for id in task.blocked_by]
                dep_names = [t.subject for t in dep_tasks if t]
                lines.append(f"      ↳ Waiting on: {', '.join(dep_names)}")

    if by_status[TaskStatus.PENDING]:
        lines.append("\n⏳ Pending:")
        for task in by_status[TaskStatus.PENDING]:
            lines.append(f"   {icons[task.status]} {task.subject}")
            if task.description:
                lines.append(f"      {task.description}")
            if task.blocked_by:
                dep_tasks = [_load_task(id) for id in task.blocked_by]
                dep_names = [t.subject for t in dep_tasks if t]
                lines.append(f"      ↳ Waiting on: {', '.join(dep_names)}")

    if by_status[TaskStatus.BLOCKED]:
        lines.append("\n⛔ Blocked:")
        for task in by_status[TaskStatus.BLOCKED]:
            lines.append(f"   {icons[task.status]} {task.subject}")
            if task.description:
                lines.append(f"      {task.description}")
            dep_tasks = [_load_task(id) for id in task.blocked_by]
            dep_names = [t.subject for t in dep_tasks if t]
            lines.append(f"      ↳ Waiting on: {', '.join(dep_names)}")

    if by_status[TaskStatus.COMPLETED]:
        lines.append(f"\n✓ Completed ({len(by_status[TaskStatus.COMPLETED])} tasks total - use task_get to view details)")

    lines.append("\n" + "─" * 42)
    return "\n".join(lines)


# Tool definitions
TASK_CREATE_TOOL = {
    "name": "task_create",
    "description": "Create a new task. Can specify dependencies via blocked_by list.",
    "input_schema": {
        "type": "object",
        "properties": {
            "subject": {"type": "string", "description": "Task subject (required)"},
            "description": {"type": "string", "description": "Task description (optional)"},
            "blocked_by": {"type": "array", "items": {"type": "string"}, "description": "List of task IDs that must complete first (optional)"},
        },
        "required": ["subject"],
    },
}

TASK_UPDATE_TOOL = {
    "name": "task_update",
    "description": "Update an existing task. Can update subject, description, status, or dependencies.",
    "input_schema": {
        "type": "object",
        "properties": {
            "task_id": {"type": "string", "description": "Task ID (required)"},
            "subject": {"type": "string", "description": "New subject (optional)"},
            "description": {"type": "string", "description": "New description (optional)"},
            "status": {"type": "string", "enum": ["blocked", "pending", "in_progress", "completed"], "description": "New status (optional)"},
            "blocked_by": {"type": "array", "items": {"type": "string"}, "description": "New blocked_by list (optional)"},
        },
        "required": ["task_id"],
    },
}

TASK_LIST_TOOL = {
    "name": "task_list",
    "description": "List all tasks with their status and dependencies.",
    "input_schema": {
        "type": "object",
        "properties": {},
    },
}

TASK_GET_TOOL = {
    "name": "task_get",
    "description": "Get detailed information about a specific task.",
    "input_schema": {
        "type": "object",
        "properties": {
            "task_id": {"type": "string", "description": "Task ID (required)"},
        },
        "required": ["task_id"],
    },
}
