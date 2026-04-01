from typing import Tuple, Callable, Optional

from config import client, MODEL, SYSTEM
from core.context import micro_compact, check_and_compact, full_compact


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

    while True:
        # Layer 1: Micro compact - replace tool results with placeholders
        compacted_messages = micro_compact(messages)

        # Layer 2: Check token threshold and do full compact if needed
        compacted_messages, did_compact, saved_path = check_and_compact(compacted_messages)
        if did_compact and show_output:
            print(f"\033[33m[Conversation compacted, full history saved to {saved_path.name}]\033[0m")

        response = client.messages.create(
            model=MODEL, system=system_prompt, messages=compacted_messages,
            tools=tools, max_tokens=8000
        )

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
                    if tool_name == "bash":
                        print(f"\033[33m$ {tool_input['command']}\033[0m")
                    elif tool_name == "read_file":
                        print(f"\033[33mread_file: {tool_input['file_path']}\033[0m")
                    elif tool_name == "write_file":
                        print(f"\033[33mwrite_file: {tool_input['file_path']}\033[0m")
                    elif tool_name == "edit_file":
                        print(f"\033[33medit_file: {tool_input['file_path']}\033[0m")
                    elif tool_name == "task":
                        print(f"\033[33mtask: {tool_input['description'][:50]}...\033[0m")
                    elif tool_name == "task_create":
                        print(f"\033[33mtask_create: {tool_input['subject'][:50]}...\033[0m")
                    elif tool_name == "task_update":
                        print(f"\033[33mtask_update: #{tool_input['task_id']}\033[0m")
                    elif tool_name == "task_list":
                        print(f"\033[33mtask_list\033[0m")
                    elif tool_name == "task_get":
                        print(f"\033[33mtask_get: #{tool_input['task_id']}\033[0m")
                    elif tool_name == "load_skill":
                        action = tool_input.get('action', 'load')
                        if action == 'list':
                            print(f"\033[33mload_skill: list\033[0m")
                        else:
                            print(f"\033[33mload_skill: {tool_input.get('name', '')}\033[0m")
                    elif tool_name == "compact":
                        print(f"\033[33mcompact\033[0m")

                # Execute tool
                func = dispatch[tool_name]
                output = func(**tool_input)

                # Print output
                if show_output:
                    if tool_name in ("task", "task_create", "task_update", "task_list", "task_get"):
                        print(output)
                    elif tool_name != "load_skill":
                        print(output[:200])
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": output})
        messages.append({"role": "user", "content": results})


def agent_loop(messages: list) -> bool:
    """Run main agent loop. Returns True if task tools were used."""
    from tools import TOOLS, DISPATCH
    task_used, _ = run_agent_loop(messages, TOOLS, DISPATCH, show_output=True)
    return task_used
