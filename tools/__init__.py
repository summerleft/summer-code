from tools.filesystem import (
    READ_FILE_TOOL,
    WRITE_FILE_TOOL,
    EDIT_FILE_TOOL,
    run_read_file,
    run_write_file,
    run_edit_file,
)
from tools.shell import BASH_TOOL, run_bash
from tools.task import TASK_TOOL, run_task, register_task_handler
from tools.skill import LOAD_SKILL_TOOL, run_load_skill
from tools.compact import COMPACT_TOOL, run_compact, register_compact_handler, get_compact_handler
from tools.task_manager import (
    TASK_CREATE_TOOL,
    TASK_UPDATE_TOOL,
    TASK_LIST_TOOL,
    TASK_GET_TOOL,
    create_task,
    update_task,
    list_tasks,
    get_task,
    get_task_summary,
    archive_old_tasks,
    list_archives,
    restore_archive,
)
from tools.background import (
    BACKGROUND_RUN_TOOL,
    BACKGROUND_LIST_TOOL,
    BACKGROUND_GET_TOOL,
    background_run,
    background_list,
    background_get,
)

TOOLS = [
    BASH_TOOL,
    READ_FILE_TOOL,
    WRITE_FILE_TOOL,
    EDIT_FILE_TOOL,
    TASK_TOOL,
    TASK_CREATE_TOOL,
    TASK_UPDATE_TOOL,
    TASK_LIST_TOOL,
    TASK_GET_TOOL,
    BACKGROUND_RUN_TOOL,
    BACKGROUND_LIST_TOOL,
    BACKGROUND_GET_TOOL,
    LOAD_SKILL_TOOL,
    COMPACT_TOOL,
]

DISPATCH = {
    "bash": run_bash,
    "read_file": lambda **kwargs: run_read_file(**kwargs),
    "write_file": lambda **kwargs: run_write_file(**kwargs),
    "edit_file": lambda **kwargs: run_edit_file(**kwargs),
    "task": lambda **kwargs: run_task(**kwargs),
    "task_create": lambda **kwargs: create_task(**kwargs),
    "task_update": lambda **kwargs: update_task(**kwargs),
    "task_list": lambda **kwargs: list_tasks(**kwargs),
    "task_get": lambda **kwargs: get_task(**kwargs),
    "background_run": lambda **kwargs: background_run(**kwargs),
    "background_list": lambda **kwargs: background_list(**kwargs),
    "background_get": lambda **kwargs: background_get(**kwargs),
    "load_skill": lambda **kwargs: run_load_skill(**kwargs),
    "compact": lambda **kwargs: run_compact(**kwargs),
}

# Tools without task (for subagents to prevent recursion)
TOOLS_WITHOUT_TASK = [tool for tool in TOOLS if tool["name"] != "task"]
DISPATCH_WITHOUT_TASK = {k: v for k, v in DISPATCH.items() if k != "task"}

__all__ = [
    "TOOLS",
    "DISPATCH",
    "TOOLS_WITHOUT_TASK",
    "DISPATCH_WITHOUT_TASK",
    "register_task_handler",
    "register_compact_handler",
    "get_compact_handler",
    "get_task_summary",
    "archive_old_tasks",
    "list_archives",
    "restore_archive",
]
