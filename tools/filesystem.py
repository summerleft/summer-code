from pathlib import Path

from config import WORKDIR


def _resolve_safe_path(file_path: str) -> Path:
    """Resolve path and ensure it's within the working directory sandbox."""
    path = Path(file_path)
    if not path.is_absolute():
        path = WORKDIR / path
    resolved = path.resolve()
    if WORKDIR not in resolved.parents and resolved != WORKDIR:
        raise ValueError(f"Path '{file_path}' escapes working directory sandbox")
    return resolved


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


READ_FILE_TOOL = {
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
}

WRITE_FILE_TOOL = {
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
}

EDIT_FILE_TOOL = {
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
}
