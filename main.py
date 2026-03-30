import os

from anthropic import Anthropic
from dotenv import load_dotenv

from tool_use import TOOLS, DISPATCH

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


def agent_loop(messages: list):
    while True:
        response = client.messages.create(
            model=MODEL, system=SYSTEM, messages=messages,
            tools=TOOLS, max_tokens=8000
        )

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return

        results = []
        for block in response.content:
            if block.type == "tool_use":
                tool_name = block.name
                tool_input = block.input

                # Print tool call info
                if tool_name == "bash":
                    print(f"\033[33m$ {tool_input['command']}\033[0m")
                elif tool_name == "read_file":
                    print(f"\033[33mread_file: {tool_input['file_path']}\033[0m")
                elif tool_name == "write_file":
                    print(f"\033[33mwrite_file: {tool_input['file_path']}\033[0m")
                elif tool_name == "edit_file":
                    print(f"\033[33medit_file: {tool_input['file_path']}\033[0m")

                # Execute tool
                func = DISPATCH[tool_name]
                output = func(**tool_input)

                print(output[:200])
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": output})
        messages.append({"role": "user", "content": results})


if __name__ == "__main__":
    prompt = "\x01\033[36m\x02s01 >> \x01\033[0m\x02"
    pt_prompt_text = "\033[36ms01 >> \033[0m"
    history = []
    while True:
        try:
            if pt_prompt is not None and ANSI is not None:
                query = pt_prompt(ANSI(pt_prompt_text))
            else:
                query = input(prompt)
        except (EOFError, KeyboardInterrupt):
            break
        if query.strip().lower() in ("q", "exit", ""):
            break
        history.append({"role": "user", "content": query})
        agent_loop(history)
        response_content = history[-1]["content"]
        if isinstance(response_content, list):
            for block in response_content:
                if hasattr(block, "text"):
                    print(block.text)
        print()
