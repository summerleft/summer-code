from config import SYSTEM
from core.agent import run_agent_loop
from ui.printer import print_subagent_header, print_subagent_footer


def run_subagent(description: str) -> str:
    """
    Spawn a subagent with fresh context to complete a task.

    Args:
        description: Task description for the subagent

    Returns:
        Subagent's final response text
    """
    from tools import TOOLS_WITHOUT_TASK, DISPATCH_WITHOUT_TASK

    print_subagent_header(description)

    subagent_messages = [{"role": "user", "content": description}]
    _, result = run_agent_loop(
        subagent_messages,
        TOOLS_WITHOUT_TASK,
        DISPATCH_WITHOUT_TASK,
        system_prompt=SYSTEM,
        show_output=True
    )

    print_subagent_footer()

    return result or "Subagent completed the task."
