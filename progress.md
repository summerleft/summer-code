# 迭代记录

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
