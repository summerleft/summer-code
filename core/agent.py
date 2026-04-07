from typing import Tuple
from contextlib import contextmanager

from config import client, MODEL, SYSTEM, MAX_TOKENS
from core.context import micro_compact, check_and_compact
from core.background import background_manager
from ui.printer import print_tool_call, print_tool_output, print_compact_notification
from ui.spinner import start_spinner, stop_spinner, update_spinner_message


def run_agent_loop(messages: list, tools: list, dispatch: dict,
                  system_prompt: str = SYSTEM,
                  show_output: bool = True) -> Tuple[bool, str]:
    """
    Run agent loop.

    Args:
        messages: Message list to use
        tools: Tools available to the agent
        dispatch: Dispatch map for tool execution
        system_prompt: System prompt to use
        show_output: Whether to print tool execution output

    Returns:
        (task_used, final_text) where final_text is the last assistant message text
    """
    task_used = False
    final_text = ""

    # Initialize background manager with dispatch
    background_manager.set_dispatch(dispatch)

    try:
        while True:
            # Check for completed background tasks and add to messages
            background_messages = background_manager.get_and_clear_queue()
            for bg_msg in background_messages:
                if bg_msg["type"] == "task_completed":
                    content = f"[Background task #{bg_msg['task_id']} completed]\n\nTool: {bg_msg['tool_name']}\nResult:\n{bg_msg['result']}"
                    messages.append({"role": "user", "content": content})
                elif bg_msg["type"] == "task_failed":
                    content = f"[Background task #{bg_msg['task_id']} failed]\n\nTool: {bg_msg['tool_name']}\nError: {bg_msg['error']}"
                    messages.append({"role": "user", "content": content})

            # Layer 1: Micro compact - replace tool results with placeholders
            compacted_messages = micro_compact(messages)

            # Layer 2: Check token threshold and do full compact if needed
            compacted_messages, did_compact, saved_path = check_and_compact(compacted_messages)
            if did_compact and show_output and saved_path:
                stop_spinner()
                print_compact_notification(saved_path)

            # Start spinner before API call
            start_spinner("Thinking...", style="dots")

            response = client.messages.create(
                model=MODEL, system=system_prompt, messages=compacted_messages,
                tools=tools, max_tokens=MAX_TOKENS
            )

            # Stop spinner after getting response
            stop_spinner()

            messages.append({"role": "assistant", "content": response.content})

            # Collect final text from non-tool-use responses
            if response.stop_reason != "tool_use":
                for block in response.content:
                    if hasattr(block, "type") and block.type == "text":
                        final_text += block.text
                return task_used, final_text

            results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_name = block.name
                    tool_input = block.input

                    if tool_name in ("task_create", "task_update", "task_list", "task_get"):
                        task_used = True

                    # Print tool call info
                    if show_output:
                        print_tool_call(tool_name, tool_input)

                    # Start spinner for tool execution (for long-running tools)
                    start_spinner(f"Running {tool_name}...", style="line")

                    # Execute tool
                    func = dispatch[tool_name]
                    output = func(**tool_input)

                    # Stop spinner after tool execution
                    stop_spinner()

                    # Print output
                    if show_output:
                        print_tool_output(output, tool_name)
                    results.append({"type": "tool_result", "tool_use_id": block.id,
                                    "content": output})
            messages.append({"role": "user", "content": results})
    finally:
        # Ensure spinner is always stopped
        stop_spinner()


def agent_loop(messages: list) -> bool:
    """Run main agent loop. Returns True if task tools were used."""
    from tools import TOOLS, DISPATCH
    task_used, _ = run_agent_loop(messages, TOOLS, DISPATCH, show_output=True)
    return task_used
