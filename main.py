try:
    __import__("readline")
except Exception:
    pass

try:
    from prompt_toolkit import prompt as pt_prompt
    from prompt_toolkit.formatted_text import ANSI
except Exception:
    pt_prompt = None
    ANSI = None

from tools import register_task_handler
from core import agent_loop, run_subagent
from ui import print_todo_summary


if __name__ == "__main__":
    # Register the task handler to avoid circular import
    register_task_handler(run_subagent)

    history = []
    conversations_without_todo = 0
    session_count = 1

    # Show todo summary on startup
    print_todo_summary()

    while True:
        # Generate prompt with incrementing session number
        prompt_str = f"\x01\033[36m\x02s{session_count:02d} >> \x01\033[0m\x02"
        pt_prompt_text = f"\033[36ms{session_count:02d} >> \033[0m"

        try:
            if pt_prompt is not None and ANSI is not None:
                query = pt_prompt(ANSI(pt_prompt_text))
            else:
                query = input(prompt_str)
        except (EOFError, KeyboardInterrupt):
            break

        query = query.strip()

        if query.lower() in ("q", "exit", ""):
            break

        # Handle /todo command
        if query.lower() == "/todo":
            print_todo_summary()
            continue

        # Insert reminder if no todo used in recent 3 conversations
        if conversations_without_todo >= 3:
            history.append({"role": "user", "content": "Update your todos"})
            conversations_without_todo = 0

        history.append({"role": "user", "content": query})
        todo_used = agent_loop(history)

        # Print todo summary if todo was used
        if todo_used:
            print_todo_summary()
            conversations_without_todo = 0
        else:
            conversations_without_todo += 1

        response_content = history[-1]["content"]
        if isinstance(response_content, list):
            for block in response_content:
                if hasattr(block, "text"):
                    print(block.text)
        print()

        # Increment session count for next prompt
        session_count += 1
