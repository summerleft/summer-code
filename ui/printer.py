from tools import get_todo_summary


def print_todo_summary():
    """Print the todo summary with nice formatting."""
    summary = get_todo_summary()
    print(f"\033[38;5;245m{summary}\033[0m")
    print()
