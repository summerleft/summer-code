from tools import get_task_summary


def print_task_summary():
    """Print the task summary with nice formatting."""
    summary = get_task_summary()
    print(f"\033[38;5;245m{summary}\033[0m")
    print()
