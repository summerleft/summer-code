import subprocess
from pathlib import Path

from todo_manager import run_todo, TODO_TOOL

WORKDIR = Path.cwd().resolve()

# Global handler for task tool, set by main.py to avoid circular import
_task_handler = None


def register_task_handler(handler):
    """Register the task handler function from main.py."""
    global _task_handler
    _task_handler = handler


def _resolve_safe_path(file_path: str) -> Path:
    """Resolve path and ensure it's within the working directory sandbox."""
    path = Path(file_path)
    if not path.is_absolute():
        path = WORKDIR / path
    resolved = path.resolve()
    if WORKDIR not in resolved.parents and resolved != WORKDIR:
        raise ValueError(f"Path '{file_path}' escapes working directory sandbox")
    return resolved


def run_bash(command: str) -> str:
    """Run a shell command in the working directory."""
    dangerous = ["rm -rf /", "sudo", "shutdown", "reboot", "> /dev/"]
    # Block file reading/writing commands that have dedicated tool alternatives
    blocked_file_ops = [
        "cat ", "head ", "tail ", "less ", "more ", "nano ", "vim ", "vi ",
        "echo >", "echo >>", "printf >", "printf >>", "cat >", "cat >>",
        "> ", ">> "
    ]
    if any(d in command for d in dangerous):
        return "Error: Dangerous command blocked"
    if any(op in command for op in blocked_file_ops):
        return "Error: Use read_file/write_file/edit_file tools for file operations"
    try:
        r = subprocess.run(command, shell=True, cwd=WORKDIR,
                           capture_output=True, text=True, timeout=120)
        out = (r.stdout + r.stderr).strip()
        return out[:50000] if out else "(no output)"
    except subprocess.TimeoutExpired:
        return "Error: Timeout (120s)"


def run_read_file(file_path: str, offset: int = 0, limit: int | None = None) -> str:
    """Read a file within the working directory sandbox."""
    try:
        path = _resolve_safe_path(file_path)
        if not path.is_file():
            return f"Error: '{file_path}' is not a file"
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        if offset > 0:
            lines = lines[offset:]
        if limit is not None:
            lines = lines[:limit]
        content = "".join(lines)
        return content[:50000]
    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error reading file: {e}"


def run_write_file(file_path: str, content: str) -> str:
    """Write content to a file within the working directory sandbox."""
    try:
        path = _resolve_safe_path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote to '{file_path}'"
    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error writing file: {e}"


def run_edit_file(file_path: str, old_string: str, new_string: str) -> str:
    """Edit a file by replacing old_string with new_string within the working directory sandbox."""
    try:
        path = _resolve_safe_path(file_path)
        if not path.is_file():
            return f"Error: '{file_path}' is not a file"
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        if old_string not in content:
            return f"Error: old_string not found in '{file_path}'"
        if content.count(old_string) > 1:
            return f"Error: old_string appears multiple times in '{file_path}'"
        new_content = content.replace(old_string, new_string)
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        return f"Successfully edited '{file_path}'"
    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error editing file: {e}"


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


TOOLS = [{
    "name": "bash",
    "description": "Run a shell command.",
    "input_schema": {
        "type": "object",
        "properties": {"command": {"type": "string"}},
        "required": ["command"],
    },
}, {
    "name": "read_file",
    "description": "Read a file. All paths are relative to the working directory.",
    "input_schema": {
        "type": "object",
        "properties": {
            "file_path": {"type": "string"},
            "offset": {"type": "integer", "description": "Line number to start reading from (0-indexed)"},
            "limit": {"type": "integer", "description": "Maximum number of lines to read"}
        },
        "required": ["file_path"],
    },
}, {
    "name": "write_file",
    "description": "Write content to a file. Overwrites existing files. All paths are relative to the working directory.",
    "input_schema": {
        "type": "object",
        "properties": {
            "file_path": {"type": "string"},
            "content": {"type": "string"}
        },
        "required": ["file_path", "content"],
    },
}, {
    "name": "edit_file",
    "description": "Edit a file by replacing an exact old_string with new_string. old_string must appear exactly once.",
    "input_schema": {
        "type": "object",
        "properties": {
            "file_path": {"type": "string"},
            "old_string": {"type": "string"},
            "new_string": {"type": "string"}
        },
        "required": ["file_path", "old_string", "new_string"],
    },
}, TODO_TOOL, TASK_TOOL]


DISPATCH = {
    "bash": run_bash,
    "read_file": lambda **kwargs: run_read_file(**kwargs),
    "write_file": lambda **kwargs: run_write_file(**kwargs),
    "edit_file": lambda **kwargs: run_edit_file(**kwargs),
    "todo": lambda **kwargs: run_todo(**kwargs),
    "task": lambda **kwargs: run_task(**kwargs),
}


# Tools without task (for subagents to prevent recursion)
TOOLS_WITHOUT_TASK = [tool for tool in TOOLS if tool["name"] != "task"]
DISPATCH_WITHOUT_TASK = {k: v for k, v in DISPATCH.items() if k != "task"}
