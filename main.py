import os

from anthropic import Anthropic
from dotenv import load_dotenv

from tool_use import TOOLS, DISPATCH
from todo_manager import get_todo_summary

load_dotenv(override=True)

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

# if os.getenv("DOUBAO_BASE_URL"):
#     os.environ.pop("DOUBAO_BASE_URL", None)

client = Anthropic(
    base_url=os.getenv("DOUBAO_BASE_URL"),
    api_key=os.getenv("DOUBAO_API_KEY")
)
MODEL = os.getenv("MODEL_ID")

SYSTEM = f"You are a coding agent at {os.getcwd()}. Use the provided tools to solve tasks. Act, don't explain."


def print_todo_summary():
    """Print the todo summary with nice formatting."""
    summary = get_todo_summary()
    print(f"\033[38;5;245m{summary}\033[0m")
    print()


def agent_loop(messages: list) -> bool:
    """Run agent loop. Returns True if todo tool was used."""
    todo_used = False
    while True:
        response = client.messages.create(
            model=MODEL, system=SYSTEM, messages=messages,
            tools=TOOLS, max_tokens=8000
        )

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return todo_used

        results = []
        for block in response.content:
            if block.type == "tool_use":
                tool_name = block.name
                tool_input = block.input

                if tool_name == "todo":
                    todo_used = True

                # Print tool call info
                if tool_name == "bash":
                    print(f"\033[33m$ {tool_input['command']}\033[0m")
                elif tool_name == "read_file":
                    print(f"\033[33mread_file: {tool_input['file_path']}\033[0m")
                elif tool_name == "write_file":
                    print(f"\033[33mwrite_file: {tool_input['file_path']}\033[0m")
                elif tool_name == "edit_file":
                    print(f"\033[33medit_file: {tool_input['file_path']}\033[0m")
                elif tool_name == "todo":
                    print(f"\033[33mtodo: {tool_input['action']}\033[0m")

                # Execute tool
                func = DISPATCH[tool_name]
                output = func(**tool_input)

                # Print full output for todo tools, truncated otherwise
                if tool_name == "todo":
                    print(output)
                else:
                    print(output[:200])
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": output})
        messages.append({"role": "user", "content": results})


if __name__ == "__main__":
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
