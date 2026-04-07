# My Code Agent

一个基于 LLM 的 Coding Agent，可以自主使用工具完成编程任务。

## 功能特性

### 工具集

- **bash** - 执行 shell 命令
  - 内置安全检查，阻止危险命令
  - 阻止直接通过 bash 进行文件读写（请使用专用文件工具）

- **read_file** - 读取文件
  - 支持 offset 和 limit 参数
  - 路径沙箱保护，防止逃逸工作区

- **write_file** - 写入文件
  - 自动创建父目录
  - 路径沙箱保护

- **edit_file** - 编辑文件
  - 精确字符串替换
  - 要求 old_string 只出现一次
  - 路径沙箱保护

- **task_create / task_update / task_list / task_get** - 任务管理
  - 每个任务作为独立 JSON 文件持久化存储
  - 支持任务依赖关系（blockedBy）
  - 自动解锁机制（任务完成后从其他任务的 blockedBy 中移除）
  - BLOCKED/PENDING/IN_PROGRESS/COMPLETED 状态机
  - 用户友好的显示：已完成任务只显示数量，隐藏任务 ID，依赖用名称展示
  - **工作区隔离**：不同目录的任务完全隔离存储
  - **会话隔离**：每次启动时自动归档旧任务，默认新会话从空任务开始

- **subagent (task)** - 子代理
  - 使用全新的上下文启动子代理
  - 子代理共享文件系统，但不共享对话历史
  - 防止递归调用：子代理没有 task 工具
  - 用于处理长对话中的任务，避免上下文过长

- **background_run / background_list / background_get** - 后台任务管理
  - 线程安全的任务队列跟踪状态
  - 支持后台运行任意工具（不仅是 bash）
  - 已完成任务结果自动加入对话
  - 每次 LLM turn 检查并处理完成的后台任务

- **load_skill** - 加载技能
  - 按名称加载专门知识
  - 支持 list 操作查看可用技能
  - 技能存储在 `skills/<name>/SKILL.md`，带 YAML frontmatter

- **compact** - 手动压缩对话
  - 手动触发对话历史压缩
  - 完整对话保存到 `.conversations/` 目录
  - 对话历史替换为 LLM 生成的摘要

### 上下文压缩系统

三层上下文压缩机制，有效处理上下文窗口限制：

1. **Layer 1: Micro Compact**（每次 LLM 调用前）
   - 自动将 tool results 替换为占位符 `[tool result elided]`
   - 保留最近 `KEEP_RECENT_TOOL_RESULTS` 个 tool results 完整显示
   - 保留对话结构，大幅减少 token 消耗

2. **Layer 2: Threshold Compact**（自动触发）
   - 当 token 超过 `COMPACT_THRESHOLD` 阈值时自动触发
   - 保存完整对话到 `.conversations/` 目录
   - 用 LLM 生成的摘要替换对话历史

3. **Layer 3: Manual Compact**（用户触发）
   - 用户输入 `/compact` 命令手动触发
   - Agent 可使用 `compact` 工具触发
   - 功能与 Layer 2 相同

### 用户界面特性

- 启动时显示 task 列表
- 每次用户输入前显示 task 摘要
- 输入 `/task` 命令可查看完整 task 列表
- 输入 `/compact` 命令可手动压缩对话历史
- 彩色输出显示工具调用信息
- 集中化打印模块，统一的输出风格
- **任务归档与恢复**：
  - `/task list-archives` - 列出所有归档会话
  - `/task restore` - 恢复最近一次归档的任务
  - `/task restore <name|num>` - 恢复指定归档（按名称或序号）
- **工作状态指示器**（Spinner 动画）：
  - API 调用时显示 "Thinking..." 动画（dots 风格）
  - 工具执行时显示 "Running {tool}..." 动画（line 风格）
  - 多种动画风格可选：dots、line、ball、arrow、bounce 等

### 配置常量（config.py）

- `MAX_TOKENS = 8000` - LLM 单次请求最大 token 数
- `COMPACT_THRESHOLD = 50000` - 触发自动压缩的 token 阈值
- `KEEP_RECENT_TOOL_RESULTS = 3` - Micro Compact 时保留的最近 tool result 数量

## 技能系统

### 技能目录结构

```
skills/
├── __init__.py
├── loader.py
└── <skill-name>/
    └── SKILL.md
```

### SKILL.md 格式

```markdown
---
name: Skill Name
version: 1.0.0
author: Author Name
category: category
---

# Skill Content

这里是技能的内容，会被加载到 LLM 上下文中。
```

## 快速开始

### 作为全局命令使用（推荐）

```bash
# 在项目目录下安装为全局命令
uv tool install -e .

# 配置环境变量（全局配置）
cp .env.example ~/Library/Application\ Support/summer/.env
# 编辑 ~/Library/Application\ Support/summer/.env，填入你的 API 配置

# 在任意目录使用
cd ~/your/project
summer
```

### 作为本地项目运行

```bash
# 安装依赖
uv sync

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入你的 API 配置

# 运行
python main.py
```

## 全局命令使用说明

### 数据目录

应用数据存储在以下位置：

| 平台 | 路径 |
|------|------|
| macOS | `~/Library/Application Support/summer/` |
| Linux | `~/.config/summer/` |
| Windows | `~/AppData/Roaming/summer/` |

### 配置文件

- **项目配置**：在当前项目目录放置 `.env`，仅对该项目生效
- **全局配置**：在数据目录放置 `.env`，作为默认配置

### 开发模式下的代码更新

由于使用 `uv tool install -e .`（可编辑模式）安装：

| 变更类型 | 是否需要重新安装 |
|---------|-----------------|
| 修改 .py 代码文件 | 自动生效，无需操作 |
| 修改 pyproject.toml（新增依赖等） | 需要重新运行 `uv tool install -e .` |
| 新增依赖包 | 需要重新运行 `uv tool install -e .` |

重新安装命令：
```bash
uv tool uninstall my-code-agent
uv tool install -e .
```

查看已安装的工具：
```bash
uv tool list
```

## 项目结构

```
.
├── main.py              # 主程序入口（仅 CLI 交互）
├── config.py            # 配置、全局客户端、常量定义
├── core/                # 核心逻辑层
│   ├── agent.py         # Agent 核心循环
│   ├── subagent.py      # Subagent 实现
│   ├── context.py       # 三层上下文压缩系统
│   └── background.py    # Background Manager（后台任务）
├── tools/               # 工具层
│   ├── filesystem.py    # 文件工具
│   ├── shell.py         # bash 工具
│   ├── task_manager.py  # Task Manager 工具
│   ├── skill.py         # load_skill 工具
│   ├── compact.py       # compact 工具
│   ├── background.py    # background 工具
│   └── __init__.py      # 统一导出
├── models/              # 数据模型层
│   └── task.py          # Task 数据类和 TaskStatus 枚举
├── ui/                  # UI 层
│   └── printer.py       # 集中化打印工具集
├── skills/              # 技能系统
│   ├── loader.py        # 技能加载器
│   └── <skill-name>/    # 具体技能目录
│       └── SKILL.md
├── .tasks/              # Task 持久化存储（git 忽略）
├── .conversations/      # 保存的完整对话历史（git 忽略）
├── CLAUDE.md            # 开发规则
├── progress.md          # 迭代记录
└── README.md            # 项目文档
```
