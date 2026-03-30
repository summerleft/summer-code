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

### 用户界面特性

- 启动时显示 todo 列表
- 每次用户输入前显示 todo 列表
- 输入 `/todo` 命令可查看 todo 列表
- 彩色输出显示工具调用信息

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
├── main.py          # 主程序入口
├── tool_use.py      # 工具定义和分发
├── todo_manager.py  # Todo 管理
├── CLAUDE.md        # 开发规则
├── progress.md      # 迭代记录
└── README.md        # 项目文档
```
