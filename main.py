import os

from anthropic import Anthropic
from dotenv import load_dotenv

from tool_use import TOOLS, DISPATCH, TOOLS_WITHOUT_TASK, DISPATCH_WITHOUT_TASK, register_task_handler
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


def run_agent_loop(messages: list, tools: list, dispatch: dict,
                  system_prompt: str = SYSTEM,
                  show_output: bool = True) -> tuple[bool, str]:
    """
    Run agent loop.

    Args:
        messages: Message list to use
        tools: Tools available to the agent
        dispatch: Dispatch map for tool execution
        system_prompt: System prompt to use
        show_output: Whether to print tool execution output

    Returns:
        (todo_used, final_text) where final_text is the last assistant message text
    """
    todo_used = False
    final_text = ""

    while True:
        response = client.messages.create(
            model=MODEL, system=system_prompt, messages=messages,
            tools=tools, max_tokens=8000
        )

        messages.append({"role": "assistant", "content": response.content})

        # Collect final text from non-tool-use responses
        if response.stop_reason != "tool_use":
            for block in response.content:
                if hasattr(block, "type") and block.type == "text":
                    final_text += block.text
            return todo_used, final_text

        results = []
        for block in response.content:
            if block.type == "tool_use":
                tool_name = block.name
                tool_input = block.input

                if tool_name == "todo":
                    todo_used = True

                # Print tool call info
                if show_output:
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
                    elif tool_name == "task":
                        print(f"\033[33mtask: {tool_input['description'][:50]}...\033[0m")

                # Execute tool
                func = dispatch[tool_name]
                output = func(**tool_input)

                # Print output
                if show_output:
                    if tool_name in ("todo", "task"):
                        print(output)
                    else:
                        print(output[:200])
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": output})
        messages.append({"role": "user", "content": results})


def agent_loop(messages: list) -> bool:
    """Run main agent loop. Returns True if todo tool was used."""
    todo_used, _ = run_agent_loop(messages, TOOLS, DISPATCH, show_output=True)
    return todo_used


def run_subagent(description: str) -> str:
    """
    Spawn a subagent with fresh context to complete a task.

    Args:
        description: Task description for the subagent

    Returns:
        Subagent's final response text
    """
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
