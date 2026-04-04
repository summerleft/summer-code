from config import SYSTEM
from core.agent import run_agent_loop


def run_subagent(description: str) -> str:
    """
    Spawn a subagent with fresh context to complete a task.

    Args:
        description: Task description for the subagent

    Returns:
        Subagent's final response text
    """
    from tools import TOOLS_WITHOUT_TASK, DISPATCH_WITHOUT_TASK

    print(f"\033[35m╔══════════════════════════════════════╗\033[0m")
    print(f"\033[35m║     Starting Subagent                 ║\033[0m")
    print(f"\033[35m╚══════════════════════════════════════╝\033[0m")
    print(f"\033[35mTask: {description}\033[0m")
    print()

    subagent_messages = [{"role": "user", "content": description}]
    _, result = run_agent_loop(
        subagent_messages,
        TOOLS_WITHOUT_TASK,
        DISPATCH_WITHOUT_TASK,
        system_prompt=SYSTEM,
        show_output=True
    )

    print()
    print(f"\033[35m╔══════════════════════════════════════╗\033[0m")
    print(f"\033[35m║     Subagent Complete                  ║\033[0m")
    print(f"\033[35m╚══════════════════════════════════════╝\033[0m")

    return result or "Subagent completed the task."
