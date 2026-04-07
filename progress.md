# 迭代记录

## 2026-04-07: 新增 Spinner 工作状态指示器

### 需求
1. 当前脚手架工具在执行的时候，用户分不出来它是在工作还是卡死了。每次输入一个命令之后，什么都不知道。需要设计一个动画效果，当 agent 在工作的时候让用户知道它的状态。

### 变更
- 新增 `ui/spinner.py` - Spinner 动画组件，支持多种动画风格（dots、line、ball、arrow、bounce 等）
  - `Spinner` 类 - 核心 spinner 实现，使用后台线程运行动画
  - `start_spinner()` / `stop_spinner()` / `update_spinner_message()` - 全局 spinner 控制函数
  - `SpinnerContext` - 上下文管理器支持
- 更新 `ui/__init__.py` - 导出 spinner 相关组件
- 更新 `core/agent.py` - 集成 spinner：
  - API 调用前启动 spinner（"Thinking..."，dots 风格）
  - 收到响应后停止 spinner
  - 工具执行前启动 spinner（"Running {tool_name}..."，line 风格）
  - 工具执行后停止 spinner
  - finally 块确保 spinner 总是被停止
- 更新 `README.md` - 添加工作状态指示器功能说明

---

## 2026-04-06: 任务工作区隔离与会话隔离

### 需求
1. 每个目录下的task进度应该单独管理，不同项目的任务不能混在一起显示
2. 每次重新启动summer时，需要清空之前的任务，除非用户明确告诉agent回顾以前的任务

### 变更
- 更新 `config.py` - 添加 `_get_work_dir_hash()` 函数和 `WORK_DIR_HASH` 常量
- 更新 `tools/task_manager.py` - 重构任务存储路径：
  - `TASKS_ROOT` = APPDIR/.tasks
  - `WORKSPACE_TASKS_ROOT` = TASKS_ROOT/<work_dir_hash>
  - `TASKS_DIR` = WORKSPACE_TASKS_ROOT/current
  - 新增 `archive_old_tasks()` - 归档当前会话任务到时间戳目录
  - 新增 `list_archives()` - 列出所有归档会话
  - 新增 `restore_archive()` - 从归档恢复任务
- 更新 `tools/__init__.py` - 导出新的归档相关函数
- 更新 `main.py` - 启动时自动归档旧任务，新增 `/task` 子命令：
  - `/task` - 显示当前任务摘要
  - `/task list-archives` - 列出可用的归档
  - `/task restore` - 恢复最近的归档
  - `/task restore <name|num>` - 恢复指定归档
  - 修复循环导入问题 - 在 main.py 内联 Colors 定义避免从 ui.printer 导入导致循环依赖

---

## 2026-04-05: 配置全局命令行工具 `summer`

### 需求
1. 把项目变成可全局调用的命令行工具，在任意目录输入 `summer` 即可使用
2. 数据目录（.tasks、.conversations）应该存储在应用配置目录，而不是当前工作目录
3. .env 配置可以在当前目录或应用配置目录读取

### 变更
- 重构 `main.py` - 提取 `main()` 入口函数，添加 `_setup_workspace()` 和 `_get_app_dir()`
- 更新 `config.py` - 添加 `_get_app_dir()`、`_get_work_dir()`，区分 `WORKDIR`（工作目录）和 `APPDIR`（数据目录）
- 更新 `tools/task_manager.py` - 使用 `APPDIR` 存储任务数据
- 更新 `core/context.py` - 使用 `APPDIR` 存储对话历史
- 更新 `pyproject.toml` - 添加 `[project.scripts]` 配置 `summer = "main:main"`，添加 setuptools 包配置
- 更新 `README.md` - 添加全局命令使用说明
- 更新 `.gitignore` - 添加 *.egg-info/、dist/、build/
- 用 `uv tool install -e .` 安装为全局工具

---

## 2026-04-04: 更新文档并移动 CLAUDE.md

### 变更
- 更新 `.claude/CLAUDE.md` - 同步最新项目结构（background.py、task_manager.py、skills/loader.py、集中化 UI 打印模块约定）
- 更新 `README.md` - 添加后台任务、Task Manager、配置常量等最新功能说明
- 移动 `CLAUDE.md` → `.claude/CLAUDE.md`

---

## 2026-04-04: 重构：集中化 UI 打印模块

### 需求
1. 代码库中存在大量分散的 `print()` 语句，使用硬编码的 ANSI 颜色码
2. `ui/printer.py` 模块未被充分利用，仅提供一个函数
3. 存在魔术数字硬编码在 `core/agent.py` 和 `core/context.py` 中
4. `core/agent.py` 中的工具调用日志使用冗长的 if-elif 链

### 变更
- 增强 `ui/printer.py` - 添加完整的打印工具集：
  - `Colors` 类统一管理 ANSI 颜色常量
  - `print_tool_call()` - 替换冗长的 if-elif 链
  - `print_tool_output()` - 标准化工具输出打印
  - `print_status()` - 通用状态消息打印
  - `print_compact_notification()` - 上下文压缩通知
  - `print_subagent_header()` / `print_subagent_footer()` - 子代理横幅
  - `print_response()` - 最终响应打印
- 更新 `config.py` - 添加可配置常量：
  - `MAX_TOKENS = 8000`
  - `COMPACT_THRESHOLD = 50000`
  - `KEEP_RECENT_TOOL_RESULTS = 3`
- 重构 `core/agent.py` - 使用集中化打印函数，从 config 导入常量
- 重构 `core/subagent.py` - 使用集中化打印函数
- 重构 `main.py` - 使用集中化打印函数
- 更新 `core/context.py` - 从 config 导入常量

---

## 2026-04-04: 新增 Background Manager

### 需求
1. 新增 Background Manager，支持后台运行长时间任务：
   - 线程安全的 inform queue 跟踪任务状态
   - `run()` 方法启动 daemon 线程并立即返回
   - `_execute()` 方法在子进程中执行任务并把结果放入 inform queue
   - 每次 LLM turn 清空 inform queue
   - 三个工具：background_run, background_list, background_get
   - 支持后台运行任意工具（不仅是 bash）
   - 已完成任务结果自动加入对话

### 变更
- 新增 `core/background.py` - BackgroundManager 单例，线程安全队列，任务跟踪
- 新增 `tools/background.py` - background_run/background_list/background_get 工具
- 更新 `tools/__init__.py` - 导出三个新工具
- 更新 `core/agent.py` - 集成 BackgroundManager，每次轮询检查队列并添加完成任务到消息
- 更新 `config.py` - system prompt 提及 background 工具

---

## 2026-04-04: 优化 Task Manager 用户体验

### 需求
1. 优化 Task Manager 用户体验：
   - 已完成任务在列表中只显示数量，不展开详情
   - 任务列表不显示 ID（人不需要知道，Agent 内部用）
   - 依赖关系显示任务名称而不是 ID
   - 工具返回值给 Agent 包含 ID（Agent 需要调用 task_update/task_get）

### 变更
- 更新 `tools/task_manager.py` - 隐藏任务 ID 显示，依赖用名称展示，已完成任务只显示数量

---

## 2026-04-01: 新增 Task Manager 替换 Todo Manager

### 需求
1. 用新的 Task Manager 替换 Todo Manager，支持：
   - 每个任务作为独立 JSON 文件持久化存储（.tasks/ 目录）
   - 任务依赖关系（blockedBy）
   - 自动解锁机制（任务完成后从其他任务的 blockedBy 中移除）
   - BLOCKED/PENDING/IN_PROGRESS/COMPLETED 状态机
   - 四个工具：task_create, task_update, task_list, task_get

### 变更
- 新增 `models/task.py` - TaskStatus 枚举和 Task 数据类（带 blocked_by 和时间戳）
- 新增 `tools/task_manager.py` - TaskManager 实现，JSON 文件持久化，依赖自动解锁
- 更新 `tools/__init__.py` - 导出四个新 task 工具，移除 todo 相关
- 更新 `core/agent.py` - task_used 跟踪，新工具打印逻辑，修复返回值变量名
- 更新 `ui/printer.py` - print_task_summary 替换 print_todo_summary
- 更新 `ui/__init__.py` - 导出 print_task_summary
- 更新 `main.py` - /task 命令替换 /todo，提醒文案更新
- 更新 `config.py` - system prompt 提及 task 工具
- 更新 `models/__init__.py` - 导出 Task/TaskStatus 替代 Todo/TodoStatus
- 删除 `tools/todo.py` 和 `models/todo.py`
- 更新 `.gitignore` - 添加 `.tasks/` 目录

---

## 2026-04-01: 新增三层上下文压缩系统

### 需求
1. 实现三层上下文压缩系统，解决上下文窗口限制问题：
   - Layer 1: micro_compact - 每次 LLM 调用前，将 tool results 替换为占位符
   - Layer 2: 当 tokens > 50000 阈值时，保存完整对话到磁盘，让 LLM 生成摘要
   - Layer 3: 当用户手动调用 "compact" 工具时，触发与 Layer 2 相同的压缩功能

### 变更
- 修复 `tools/skill.py` 中参数顺序问题（action 在前，name 可选）
- 修复 `core/agent.py` 中 load_skill 工具输出重复打印问题（不打印工具输出，只看 agent 自然语言回复）
- 新增 `core/context.py` - 三层上下文压缩系统实现
- 新增 `tools/compact.py` - compact 工具（使用注册模式）
- 更新 `core/agent.py` - 集成 micro_compact 和阈值压缩
- 更新 `tools/__init__.py` - 导出 compact 工具
- 更新 `main.py` - 注册 compact 处理器，支持 `/compact` 命令
- 更新 `.gitignore` - 忽略 `.conversations/` 目录

---

## 2026-04-01: 新增 Skill Loader 系统

### 需求
1. 设计 skill loader 系统，扫描 `skills/<name>/SKILL.md` 文件。
2. SKILL.md 文件带有 YAML frontmatter。
3. 添加一个名为 "load_skill" 的工具，agent 可以用它按名称加载专门知识。
4. 在 system prompt 中提示 agent 可以使用 load_skill 工具加载专门知识。

### 变更
- 新增 `skills/` 目录结构
- 新增 `skills/loader.py` - Skill 加载器，支持 YAML frontmatter 解析
- 新增 `skills/__init__.py` - 导出技能加载接口
- 新增 `tools/skill.py` - load_skill 工具（支持 load/list 操作）
- 更新 `tools/__init__.py` 导出新工具
- 更新 `core/agent.py` 支持打印 load_skill 工具调用
- 新增 `skills/example/SKILL.md` - 示例技能
- 更新 `config.py` 在 system prompt 中提示 load_skill 可用
- 更新 `README.md` 添加技能系统文档

---

## 2026-04-01: 重构项目结构

### 需求
1. 重构项目结构，当前结构分散在 main.py、todo_manager.py、tool_use.py 三个文件中，不清晰。
2. 按照新的工程结构规范重构：建立 config.py、core/、tools/、models/、ui/ 目录结构。
3. 在 CLAUDE.md 中记录后续迭代的工程结构规则，保证后续工程结构的一致性。
4. 修复 CLAUDE.md 中目录结构与实际不符的问题（移除不存在的 tools/base.py）。

### 变更
- 新建目录结构：core/、tools/、models/、ui/
- 新增 config.py - 配置和全局客户端
- 新增 core/agent.py - Agent 核心循环逻辑
- 新增 core/subagent.py - Subagent 实现
- 新增 tools/filesystem.py - 文件工具
- 新增 tools/shell.py - bash 工具
- 新增 tools/todo.py - Todo 工具
- 新增 tools/task.py - Task 工具定义
- 新增 tools/__init__.py - 统一导出 TOOLS、DISPATCH 等
- 新增 models/todo.py - Todo 数据类
- 新增 ui/printer.py - 打印相关函数
- 重构 main.py - 仅保留 CLI 交互逻辑
- 删除旧文件：todo_manager.py、tool_use.py
- 更新 CLAUDE.md，添加工程结构规范
- 修复 CLAUDE.md 中目录结构与实际不符的问题

---

## 2026-03-30: 新增 Subagents 功能

### 需求
1. 新增 Subagents 功能：Agent 工作时间越长，messages 数组变得越长，导致巨大的上下文。
2. 添加一个名为 "task" 的工具，描述为 "Spawn a subagent with fresh context. It shares the filesystem but not conversation history."。
3. 子代理从空的 messages 数组开始，自己循环执行，返回文本给父代理。
4. 子代理拥有所有工具，除了 "task" 工具，以避免递归调用。

### 变更
- 修改 main.py，重构 agent_loop 为可接受自定义 tools 和 messages 的 `run_agent_loop()`
- 新增 `run_subagent()` 函数，带边框输出显示子代理执行
- 在 tool_use.py 中添加 task 工具
- 使用注册模式避免循环导入（`register_task_handler()`）
- 子代理使用 `TOOLS_WITHOUT_TASK` / `DISPATCH_WITHOUT_TASK`，不包含 task 工具，防止递归
- 更新 README.md 添加 Subagents 功能说明

---

## 2026-03-30: 新增 Todo 管理工具和 bug 修复

### 需求
1. 在多步任务中，Agent 可能会丢失进度：重复任务、跳过步骤或执行错误。随着对话长度增加，严重性也会增加：工具结果会填充上下文，导致 system prompt 的影响被稀释。
2. 创建一个新文件，包含名为 TodoManager 的新类。
3. 只允许一个 todo 处于 "in_progress" 状态。
4. "todo" 也被视为 dispatch map 中的一个工具。
5. 如果 Agent 在最近 3 次对话中没有使用 todo 工具，插入提醒 "Update your todos"。
6. 当调用 todo 相关的工具时，打印详细信息，包括已完成、未完成和将来要执行的 todo。
7. 实现：启动时显示 todo 列表、用户可以输入 `/todo` 查看 todo 列表。
8. 在 CLAUDE.md 新增规则：每次新增功能/特性都在 README.md 文档中更新，介绍这个项目。
9. 初始化 README.md 文档。
10. 修复bug：只在 todo 有变更的时候才打印，而不是每次都打印。
11. 修复bug：会话编号递增（s01, s02, s03...）。
12. 更新 .gitignore，添加 __pycache__ 和 *.pyc。

### 变更
- 新增 todo_manager.py，包含 TodoManager 类
- 新增 todo 工具到 TOOLS 和 DISPATCH
- 修改 main.py 跟踪 todo 使用次数，在需要时插入提醒
- 增强 todo_manager.py，提供详细的 todo 列表格式化输出（按状态分组显示）
- 修改 main.py：
  - 启动时显示 todo 列表
  - 支持 `/todo` 命令查看 todo 列表
  - 调用 todo 工具时打印完整的 todo 状态
  - 只在 todo 被使用时才打印 todo 列表
  - 会话编号从 s01 开始，每次用户输入后递增
- 更新 CLAUDE.md，新增 README 管理规则
- 初始化 README.md，包含项目介绍和功能特性文档
- 更新 .gitignore，添加 __pycache__/ 和 *.pyc

---

## 2026-03-30: 新增文件操作工具集

### 需求
1. 当前只有一个 bash tool，所有操作都走 shell，存在安全性问题。需要实现四个函数：run_bash, run_read, run_write, run_edit。每个工具对应一个处理函数，并实现路径沙箱，防止逃逸工作区。通过 dispatch map 将工具名映射到处理函数。

2. 优化工具函数命名，read/write/edit 后面都新增 `_file` 后缀，明确标识这些 tool 是和文件相关的。

3. 修改 main.py 集成 tool_use.py 中的工具，使其可以使用所有定义的工具。

4. 防止模型使用 bash 进行文件相关操作，优先使用专用的文件工具（仅限制有专用工具替代的命令）。

### 变更
- 新增 tool_use.py，包含：
  - `_resolve_safe_path()` - 路径沙箱，防止逃逸工作区
  - `run_bash()` - bash 命令执行
  - `run_read_file()` - 读取文件（支持 offset/limit）
  - `run_write_file()` - 写入文件
  - `run_edit_file()` - 编辑文件（精确替换）
  - `TOOLS` - 4个工具的完整定义
  - `DISPATCH` - 工具名到处理函数的映射
- 新增 CLAUDE.md - 开发规则和约定
- 新增 progress.md - 迭代开发记录
- 修改 main.py：
  - 从 tool_use 导入 TOOLS 和 DISPATCH
  - 使用 DISPATCH 分发工具调用
  - 支持打印不同工具的调用信息
  - 移除了原有的 TOOLS 和 run_bash 定义
- 增强 tool_use.py 中的 run_bash()，仅禁止有专用工具替代的文件操作命令（cat/head/tail/echo>/等），mkdir/rmdir/mv/cp/rm 等仍可通过 bash 使用
