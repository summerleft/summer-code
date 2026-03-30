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
