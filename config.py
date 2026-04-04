import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv(override=True)

WORKDIR = Path.cwd().resolve()

client = Anthropic(
    base_url=os.getenv("DOUBAO_BASE_URL"),
    api_key=os.getenv("DOUBAO_API_KEY")
)
MODEL = os.getenv("MODEL_ID")

SYSTEM = f"You are a coding agent at {os.getcwd()}. Use the provided tools to solve tasks. Act, don't explain. Use task_create/task_update/task_list/task_get to manage tasks with dependencies. You can use load_skill to load specialized knowledge when needed."

# Agent configuration
MAX_TOKENS = 8000

# Context compression configuration
COMPACT_THRESHOLD = 50000
KEEP_RECENT_TOOL_RESULTS = 3
