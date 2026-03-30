from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class TodoStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass
class Todo:
    id: int
    subject: str
    description: str
    status: TodoStatus = TodoStatus.PENDING


@dataclass
class TodoManager:
    todos: List[Todo] = field(default_factory=list)
    _next_id: int = field(default=1, init=False, repr=False)

    def add_todo(self, subject: str, description: str = "") -> str:
        """Add a new todo item."""
        todo = Todo(
            id=self._next_id,
            subject=subject,
            description=description,
            status=TodoStatus.PENDING
        )
        self.todos.append(todo)
        self._next_id += 1
        return f"Added todo #{todo.id}: {subject}"

    def start_todo(self, todo_id: int) -> str:
        """Start a todo (mark as in_progress). Only one todo can be in_progress."""
        todo = self._find_todo(todo_id)
        if not todo:
            return f"Error: Todo #{todo_id} not found"

        # Clear any existing in_progress todo
        for t in self.todos:
            if t.status == TodoStatus.IN_PROGRESS:
                t.status = TodoStatus.PENDING

        todo.status = TodoStatus.IN_PROGRESS
        return f"Started todo #{todo.id}: {todo.subject}"

    def complete_todo(self, todo_id: int) -> str:
        """Mark a todo as completed."""
        todo = self._find_todo(todo_id)
        if not todo:
            return f"Error: Todo #{todo_id} not found"
        todo.status = TodoStatus.COMPLETED
        return f"Completed todo #{todo.id}: {todo.subject}"

    def list_todos(self) -> str:
        """List all todos with their status."""
        if not self.todos:
            return "No todos"

        lines = ["Todos:"]
        for todo in self.todos:
            status_icon = {
                TodoStatus.PENDING: "○",
                TodoStatus.IN_PROGRESS: "●",
                TodoStatus.COMPLETED: "✓"
            }[todo.status]
            lines.append(f"  {status_icon} #{todo.id} [{todo.status.value}] {todo.subject}")
            if todo.description:
                lines.append(f"      {todo.description}")
        return "\n".join(lines)

    def get_detailed_summary(self) -> str:
        """Get a detailed summary grouped by status."""
        if not self.todos:
            return "📋 No todos"

        in_progress = [t for t in self.todos if t.status == TodoStatus.IN_PROGRESS]
        pending = [t for t in self.todos if t.status == TodoStatus.PENDING]
        completed = [t for t in self.todos if t.status == TodoStatus.COMPLETED]

        lines = ["╔══════════════════════════════════════╗",
                 "║           Todo Summary                 ║",
                 "╚══════════════════════════════════════╝"]

        if in_progress:
            lines.append("\n📌 In Progress:")
            for todo in in_progress:
                lines.append(f"   ● #{todo.id} {todo.subject}")
                if todo.description:
                    lines.append(f"      {todo.description}")

        if pending:
            lines.append("\n⏳ Pending:")
            for todo in pending:
                lines.append(f"   ○ #{todo.id} {todo.subject}")
                if todo.description:
                    lines.append(f"      {todo.description}")

        if completed:
            lines.append(f"\n✓ Completed ({len(completed)}):")
            for todo in completed:
                lines.append(f"   ✓ #{todo.id} {todo.subject}")

        lines.append("\n" + "─" * 42)
        return "\n".join(lines)

    def _find_todo(self, todo_id: int) -> Optional[Todo]:
        for todo in self.todos:
            if todo.id == todo_id:
                return todo
        return None


# Global todo manager instance
_todo_manager = TodoManager()


def run_todo(action: str, subject: str = "", description: str = "", todo_id: int = 0) -> str:
    """Handle todo tool calls.

    Actions:
    - add: subject (required), description (optional)
    - start: todo_id (required)
    - complete: todo_id (required)
    - list: no args
    """
    if action == "add":
        if not subject:
            return "Error: subject is required for add action"
        result = _todo_manager.add_todo(subject, description)
        return f"{result}\n\n{_todo_manager.get_detailed_summary()}"
    elif action == "start":
        if todo_id <= 0:
            return "Error: todo_id is required for start action"
        result = _todo_manager.start_todo(todo_id)
        return f"{result}\n\n{_todo_manager.get_detailed_summary()}"
    elif action == "complete":
        if todo_id <= 0:
            return "Error: todo_id is required for complete action"
        result = _todo_manager.complete_todo(todo_id)
        return f"{result}\n\n{_todo_manager.get_detailed_summary()}"
    elif action == "list":
        return _todo_manager.get_detailed_summary()
    else:
        return f"Error: Unknown action '{action}'. Use add/start/complete/list."


def get_todo_summary() -> str:
    """Get the detailed todo summary for display."""
    return _todo_manager.get_detailed_summary()


TODO_TOOL = {
    "name": "todo",
    "description": "Manage todo list for tracking multi-step tasks. Only one todo can be 'in_progress' at a time.",
    "input_schema": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["add", "start", "complete", "list"],
                "description": "Action to perform"
            },
            "subject": {"type": "string", "description": "Todo subject (for add action)"},
            "description": {"type": "string", "description": "Todo description (optional, for add action)"},
            "todo_id": {"type": "integer", "description": "Todo ID (for start/complete actions)"}
        },
        "required": ["action"],
    },
}
