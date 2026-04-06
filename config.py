import os
import sys
import hashlib
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv


def _get_work_dir_hash(work_dir: Path) -> str:
    """Get a stable hash identifier for the working directory."""
    path_str = str(work_dir.resolve())
    return hashlib.md5(path_str.encode("utf-8")).hexdigest()[:12]


def _get_app_dir() -> Path:
    """Get application data directory."""
    app_dir_env = os.environ.get("SUMMER_APP_DIR")
    if app_dir_env:
        return Path(app_dir_env)
    if sys.platform == "darwin":
        app_dir = Path.home() / "Library" / "Application Support" / "summer"
    elif sys.platform == "win32":
        app_dir = Path.home() / "AppData" / "Roaming" / "summer"
    else:
        app_dir = Path.home() / ".config" / "summer"
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def _get_work_dir() -> Path:
    """Get working directory (where user runs summer from)."""
    work_dir_env = os.environ.get("SUMMER_WORK_DIR")
    if work_dir_env:
        return Path(work_dir_env)
    return Path.cwd().resolve()


# Load .env from current directory or app directory
app_dir = _get_app_dir()
work_dir = _get_work_dir()

env_path = work_dir / ".env"
if not env_path.exists():
    env_path = app_dir / ".env"
if env_path.exists():
    load_dotenv(env_path, override=True)

# Directories
WORKDIR = work_dir  # Working directory (where user runs summer)
APPDIR = app_dir    # Application data directory (stores tasks, conversations)

client = Anthropic(
    base_url=os.getenv("DOUBAO_BASE_URL"),
    api_key=os.getenv("DOUBAO_API_KEY")
)
MODEL = os.getenv("MODEL_ID")

SYSTEM = f"You are a coding agent at {WORKDIR}. Use the provided tools to solve tasks. Act, don't explain. Use task_create/task_update/task_list/task_get to manage tasks with dependencies. You can use load_skill to load specialized knowledge when needed."

# Agent configuration
MAX_TOKENS = 8000

# Context compression configuration
COMPACT_THRESHOLD = 50000
KEEP_RECENT_TOOL_RESULTS = 3

# Workspace identifier
WORK_DIR_HASH = _get_work_dir_hash(work_dir)
