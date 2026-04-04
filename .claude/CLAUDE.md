# 开发规则

## 项目性质

这是一个 **Coding Agent** 项目。不要随意修改 SYSTEM prompt，以免影响 Agent 的效果。

## 文档管理

- `CLAUDE.md` - 记录开发规则和约定
- `progress.md` - 记录迭代开发过程
- `README.md` - 项目介绍和功能特性文档

## 迭代记录管理

- 迭代记录统一放在 `progress.md` 中
- progress.md 中的"未提交"部分收集当前开发的需求和变更
- 每次 git commit 时，将"未提交"部分整理为带日期的正式记录

## README 管理

- 每次新增功能/特性时，都需要更新 `README.md` 文档
- README.md 应该介绍项目，并记录所有功能特性

## 工程结构

### 目录结构

```
my-code-agent/
├── main.py                    # [轻量] CLI 入口，只负责交互
├── config.py                  # 配置和全局客户端、常量定义
├── core/                      # 核心逻辑层
│   ├── __init__.py
│   ├── agent.py              # Agent 核心循环逻辑
│   ├── subagent.py           # Subagent 实现
│   ├── context.py            # 三层上下文压缩系统
│   └── background.py         # Background Manager（后台任务管理）
├── tools/                     # 工具层
│   ├── __init__.py           # 导出 TOOLS, DISPATCH 等
│   ├── filesystem.py         # 文件工具 (read_file/write_file/edit_file)
│   ├── shell.py              # bash 工具
│   ├── task_manager.py       # Task Manager 工具（task_create/task_update/task_list/task_get）
│   ├── skill.py              # load_skill 工具
│   ├── compact.py            # compact 工具
│   ├── background.py         # background 工具（background_run/background_list/background_get）
│   └── task.py               # 旧 task 工具定义（保留用于注册模式）
├── models/                    # 数据模型层
│   ├── __init__.py
│   └── task.py               # Task 数据类和 TaskStatus 枚举
├── ui/                        # UI 层
│   ├── __init__.py
│   └── printer.py            # 集中化打印工具集（Colors、工具调用打印、状态打印等）
├── skills/                    # 技能系统
│   ├── __init__.py
│   ├── loader.py             # 技能加载器
│   └── <skill-name>/         # 具体技能目录
│       └── SKILL.md          # 技能内容（带 YAML frontmatter）
├── .tasks/                    # Task 持久化存储（git 忽略）
├── .conversations/            # 保存的完整对话历史（git 忽略）
└── .claude/                   # Claude 配置目录
```

### 模块职责划分

| 模块 | 职责 |
|------|------|
| `main.py` | 仅作为 CLI 入口，负责用户交互循环 |
| `config.py` | 全局配置、客户端初始化、常量定义（MAX_TOKENS、COMPACT_THRESHOLD 等） |
| `core/` | Agent 核心逻辑，不依赖 tools/ 具体实现 |
| `tools/` | 所有工具的定义和实现，通过 `__init__.py` 统一导出 |
| `models/` | 纯数据类，无业务逻辑 |
| `ui/` | 所有打印、输出格式化相关函数（集中化打印模块） |
| `skills/` | 技能加载器和技能内容 |

### 新增功能的放置规则

1. **新增工具** → 放在 `tools/` 目录下，按功能分类命名
2. **新增数据类** → 放在 `models/` 目录下
3. **新增 Agent 逻辑** → 放在 `core/` 目录下
4. **新增打印/UI** → 放在 `ui/` 目录下
5. **新增配置/常量** → 放在 `config.py`

### 依赖规则

- `main.py` 可以依赖所有模块
- `core/` 只依赖 `config.py` 和 `tools/` 的导出接口（不依赖具体工具实现）
- `tools/` 可以依赖 `config.py`、`models/`、`ui/`
- `models/` 不依赖任何其他模块（除了标准库）
- `ui/` 可以依赖 `models/`、`config.py`

### 避免循环依赖

- 如果工具需要调用 core 层逻辑（如 task 工具、compact 工具），使用**注册模式**
- 工具层只定义接口，实际实现在入口处注入

### UI 打印模块约定

- 所有打印操作统一通过 `ui/printer.py` 中的函数进行
- 使用 `Colors` 类管理 ANSI 颜色常量，避免硬编码
- 新增打印需求时，在 `ui/printer.py` 中添加对应函数，不要在业务代码中直接 `print()`
