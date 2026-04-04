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

from tools import register_task_handler, register_compact_handler
from core import agent_loop, run_subagent
from core.context import check_and_compact
from ui import print_task_summary
from ui.printer import print_status, print_response

# Use a mutable container to hold history so compact handler can modify it
# without needing nonlocal/global
_history_container = []


if __name__ == "__main__":
    # Register the task handler to avoid circular import
    register_task_handler(run_subagent)

    # History is declared here so compact handler can access it
    history = _history_container
    conversations_without_task = 0
    session_count = 1

    # Define compact handler that has access to history
    def handle_compact():
        if not history:
            return "No conversation to compact"
        compacted, did_compact, saved_path = check_and_compact(history, force=True)
        if did_compact:
            history[:] = compacted
            return f"Conversation compacted. Full history saved to {saved_path.name}"
        return "No compaction needed"

    # Register the compact handler
    register_compact_handler(handle_compact)

    # Show task summary on startup
    print_task_summary()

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

        # Handle /task command
        if query.lower() == "/task":
            print_task_summary()
            continue

        # Handle /compact command
        if query.lower() == "/compact":
            result = handle_compact()
            print_status(result)
            continue

        # Insert reminder if no task used in recent 3 conversations
        if conversations_without_task >= 3:
            history.append({"role": "user", "content": "Update your tasks"})
            conversations_without_task = 0

        history.append({"role": "user", "content": query})
        task_used = agent_loop(history)

        # Print task summary if task was used
        if task_used:
            print_task_summary()
            conversations_without_task = 0
        else:
            conversations_without_task += 1

        response_content = history[-1]["content"]
        if isinstance(response_content, list):
            for block in response_content:
                if hasattr(block, "text"):
                    print_response(block.text)
        print()

        # Increment session count for next prompt
        session_count += 1
