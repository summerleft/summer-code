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

- **todo** - 任务管理
  - 支持 add/start/complete/list 操作
  - 同一时间只有一个 todo 可以处于 "in_progress" 状态
  - 如果 3 次对话未使用 todo 工具，会自动提醒 "Update your todos"

- **task** - 子代理（Subagent）
  - 使用全新的上下文启动子代理
  - 子代理共享文件系统，但不共享对话历史
  - 防止递归调用：子代理没有 task 工具
  - 用于处理长对话中的任务，避免上下文过长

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
   - 保留对话结构，大幅减少 token 消耗

2. **Layer 2: Threshold Compact**（自动触发）
   - 当 token 超过 50000 阈值时自动触发
   - 保存完整对话到 `.conversations/` 目录
   - 用 LLM 生成的摘要替换对话历史

3. **Layer 3: Manual Compact**（用户触发）
   - 用户输入 `/compact` 命令手动触发
   - Agent 可使用 `compact` 工具触发
   - 功能与 Layer 2 相同

### 用户界面特性

- 启动时显示 todo 列表
- 每次用户输入前显示 todo 列表
- 输入 `/todo` 命令可查看 todo 列表
- 输入 `/compact` 命令可手动压缩对话历史
- 彩色输出显示工具调用信息

## 技能系统

### 技能目录结构

```
skills/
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

```bash
# 安装依赖
uv sync

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入你的 API 配置

# 运行
python main.py
```

## 项目结构

```
.
├── main.py          # 主程序入口（仅 CLI 交互）
├── config.py        # 配置和全局客户端
├── core/            # 核心逻辑层
│   ├── agent.py     # Agent 核心循环
│   ├── subagent.py  # Subagent 实现
│   └── context.py   # 三层上下文压缩系统
├── tools/           # 工具层
│   ├── filesystem.py # 文件工具
│   ├── shell.py     # bash 工具
│   ├── todo.py      # Todo 工具
│   ├── task.py      # Task 工具定义
│   ├── skill.py     # load_skill 工具
│   ├── compact.py   # compact 工具
│   └── __init__.py  # 统一导出
├── models/          # 数据模型层
│   └── todo.py      # Todo 数据类
├── ui/              # UI 层
│   └── printer.py   # 打印函数
├── skills/          # 技能目录
│   └── example/     # 示例技能
│       └── SKILL.md
├── CLAUDE.md        # 开发规则
├── progress.md      # 迭代记录
└── README.md        # 项目文档
```
