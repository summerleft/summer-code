import queue
import threading
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional


class BackgroundTaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class BackgroundTask:
    id: str
    tool_name: str
    kwargs: Dict[str, Any]
    status: BackgroundTaskStatus
    result: Optional[str] = None
    error: Optional[str] = None
    created_at: str = ""
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.utcnow().isoformat()


class BackgroundManager:
    _instance: Optional["BackgroundManager"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.inform_queue: queue.Queue = queue.Queue()
        self.tasks: Dict[str, BackgroundTask] = {}
        self._next_id: int = 1
        self._lock: threading.Lock = threading.Lock()
        self._dispatch: Optional[Dict[str, Any]] = None

    def set_dispatch(self, dispatch: Dict[str, Any]) -> None:
        """Set the dispatch map for tool execution."""
        self._dispatch = dispatch

    def run(self, tool_name: str, **kwargs) -> str:
        """Start a background task and return immediately."""
        if self._dispatch is None:
            return "Error: BackgroundManager not initialized with dispatch"

        with self._lock:
            task_id = str(self._next_id)
            self._next_id += 1

            task = BackgroundTask(
                id=task_id,
                tool_name=tool_name,
                kwargs=kwargs,
                status=BackgroundTaskStatus.PENDING,
            )
            self.tasks[task_id] = task

        # Start daemon thread
        thread = threading.Thread(
            target=self._execute,
            args=(task_id, tool_name, kwargs),
            daemon=True,
        )
        thread.start()

        return f"Started background task #{task_id}: {tool_name}"

    def _execute(self, task_id: str, tool_name: str, kwargs: Dict[str, Any]) -> None:
        """Execute the task in a background thread."""
        task = self.tasks.get(task_id)
        if not task:
            return

        # Update status to running
        with self._lock:
            task.status = BackgroundTaskStatus.RUNNING
            task.started_at = datetime.utcnow().isoformat()

        try:
            if self._dispatch and tool_name in self._dispatch:
                result = self._dispatch[tool_name](**kwargs)
                with self._lock:
                    task.status = BackgroundTaskStatus.COMPLETED
                    task.result = result
                    task.completed_at = datetime.utcnow().isoformat()
                # Put result on inform queue
                self.inform_queue.put({
                    "type": "task_completed",
                    "task_id": task_id,
                    "tool_name": tool_name,
                    "result": result,
                })
            else:
                raise ValueError(f"Tool '{tool_name}' not found in dispatch")
        except Exception as e:
            with self._lock:
                task.status = BackgroundTaskStatus.FAILED
                task.error = str(e)
                task.completed_at = datetime.utcnow().isoformat()
            self.inform_queue.put({
                "type": "task_failed",
                "task_id": task_id,
                "tool_name": tool_name,
                "error": str(e),
            })

    def get_task(self, task_id: str) -> Optional[BackgroundTask]:
        """Get a task by ID."""
        return self.tasks.get(task_id)

    def list_tasks(self) -> Dict[str, BackgroundTask]:
        """Get all tasks."""
        return self.tasks.copy()

    def clear_queue(self) -> None:
        """Clear the inform queue."""
        while not self.inform_queue.empty():
            try:
                self.inform_queue.get_nowait()
            except queue.Empty:
                break

    def get_and_clear_queue(self) -> list:
        """Get all messages from queue and clear it."""
        messages = []
        while not self.inform_queue.empty():
            try:
                messages.append(self.inform_queue.get_nowait())
            except queue.Empty:
                break
        return messages


# Singleton instance
background_manager = BackgroundManager()
