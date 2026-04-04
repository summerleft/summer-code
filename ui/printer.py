from pathlib import Path
from typing import Any

from tools import get_task_summary


class Colors:
    """ANSI color constants."""
    RESET = "\033[0m"
    YELLOW = "\033[33m"
    PURPLE = "\033[35m"
    CYAN = "\033[36m"
    GRAY = "\033[38;5;245m"


def _print_colored(message: str, color: str) -> None:
    """Print a message with the given color."""
    print(f"{color}{message}{Colors.RESET}")


def print_task_summary() -> None:
    """Print the task summary with nice formatting."""
    summary = get_task_summary()
    _print_colored(summary, Colors.GRAY)
    print()


def print_status(message: str, color: str = Colors.YELLOW) -> None:
    """Print a status message."""
    _print_colored(message, color)


def print_compact_notification(saved_path: Path) -> None:
    """Print conversation compacted notification."""
    _print_colored(f"[Conversation compacted, full history saved to {saved_path.name}]", Colors.YELLOW)


def print_tool_call(tool_name: str, tool_input: dict) -> None:
    """
    Print a tool call with appropriate formatting.

    Args:
        tool_name: Name of the tool being called
        tool_input: Input dictionary for the tool
    """
    if tool_name == "bash":
        _print_colored(f"$ {tool_input['command']}", Colors.YELLOW)
    elif tool_name == "read_file":
        _print_colored(f"read_file: {tool_input['file_path']}", Colors.YELLOW)
    elif tool_name == "write_file":
        _print_colored(f"write_file: {tool_input['file_path']}", Colors.YELLOW)
    elif tool_name == "edit_file":
        _print_colored(f"edit_file: {tool_input['file_path']}", Colors.YELLOW)
    elif tool_name == "task":
        desc = tool_input.get('description', '')[:50]
        _print_colored(f"task: {desc}...", Colors.YELLOW)
    elif tool_name == "task_create":
        subject = tool_input.get('subject', '')[:50]
        _print_colored(f"task_create: {subject}...", Colors.YELLOW)
    elif tool_name == "task_update":
        _print_colored(f"task_update: #{tool_input['task_id']}", Colors.YELLOW)
    elif tool_name == "task_list":
        _print_colored("task_list", Colors.YELLOW)
    elif tool_name == "task_get":
        _print_colored(f"task_get: #{tool_input['task_id']}", Colors.YELLOW)
    elif tool_name == "background_run":
        _print_colored(f"background_run: {tool_input['tool_name']}", Colors.YELLOW)
    elif tool_name == "background_list":
        _print_colored("background_list", Colors.YELLOW)
    elif tool_name == "background_get":
        _print_colored(f"background_get: #{tool_input['task_id']}", Colors.YELLOW)
    elif tool_name == "load_skill":
        action = tool_input.get('action', 'load')
        if action == 'list':
            _print_colored("load_skill: list", Colors.YELLOW)
        else:
            _print_colored(f"load_skill: {tool_input.get('name', '')}", Colors.YELLOW)
    elif tool_name == "compact":
        _print_colored("compact", Colors.YELLOW)


def print_tool_output(output: Any, tool_name: str) -> None:
    """
    Print tool output with appropriate formatting.

    Args:
        output: The output from the tool
        tool_name: Name of the tool that produced the output
    """
    output_str = str(output) if output is not None else ""
    if tool_name in ("task", "task_create", "task_update", "task_list", "task_get",
                     "background_run", "background_list", "background_get"):
        print(output_str)
    elif tool_name != "load_skill":
        print(output_str[:200])


def print_subagent_header(description: str) -> None:
    """Print the subagent start banner."""
    _print_colored("╔══════════════════════════════════════╗", Colors.PURPLE)
    _print_colored("║     Starting Subagent                 ║", Colors.PURPLE)
    _print_colored("╚══════════════════════════════════════╝", Colors.PURPLE)
    _print_colored(f"Task: {description}", Colors.PURPLE)
    print()


def print_subagent_footer() -> None:
    """Print the subagent complete banner."""
    print()
    _print_colored("╔══════════════════════════════════════╗", Colors.PURPLE)
    _print_colored("║     Subagent Complete                  ║", Colors.PURPLE)
    _print_colored("╚══════════════════════════════════════╝", Colors.PURPLE)


def print_response(text: str) -> None:
    """Print the final assistant response."""
    print(text)
