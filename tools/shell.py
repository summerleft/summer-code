import subprocess

from config import WORKDIR


def run_bash(command: str) -> str:
    """Run a shell command in the working directory."""
    dangerous = ["rm -rf /", "sudo", "shutdown", "reboot", "> /dev/"]
    # Block file reading/writing commands that have dedicated tool alternatives
    blocked_file_ops = [
        "cat ", "head ", "tail ", "less ", "more ", "nano ", "vim ", "vi ",
        "echo >", "echo >>", "printf >", "printf >>", "cat >", "cat >>",
        "> ", ">> "
    ]
    if any(d in command for d in dangerous):
        return "Error: Dangerous command blocked"
    if any(op in command for op in blocked_file_ops):
        return "Error: Use read_file/write_file/edit_file tools for file operations"
    try:
        r = subprocess.run(command, shell=True, cwd=WORKDIR,
                           capture_output=True, text=True, timeout=120)
        out = (r.stdout + r.stderr).strip()
        return out[:50000] if out else "(no output)"
    except subprocess.TimeoutExpired:
        return "Error: Timeout (120s)"


BASH_TOOL = {
    "name": "bash",
    "description": "Run a shell command.",
    "input_schema": {
        "type": "object",
        "properties": {"command": {"type": "string"}},
        "required": ["command"],
    },
}
