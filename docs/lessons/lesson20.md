---
title: "Lesson 20: Deep Agents 概述"
description: "理解 Deep Agents 框架定位与核心能力，掌握 create_deep_agent 的使用"
outline: [2, 3]
---

# Lesson 20：Deep Agents 概述

<Badge type="tip" text="第六阶段：Deep Agents 框架" /> <Badge type="info" text="模块 6.1" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：理解 Deep Agents 框架定位与核心能力，掌握 create_deep_agent 的使用

**核心知识点**：
- Deep Agents 框架定位（与 create_agent 的区别）
- create_deep_agent API 详解
- 内置工具：文件系统、规划 (write_todos)、子代理 (task)
- 综合实战：基础 Deep Agent 应用
- Lesson 5: create_agent 基础
- Lesson 15: 多代理协作
- 本课不涉及 backend 配置（见 Lesson 21）
- 本课不涉及 subagents 配置（见 Lesson 22）
- 本课不涉及 memory 参数（见 Lesson 23）
:::

> 原始完整文件：`lesson20_deepagents_overview.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：Deep Agents 框架定位** | 理解 Deep Agents 与 create_agent 的区别 | `python demos/lesson20/example_1.py` |
| 2 | **示例 2：内置文件系统工具** | 掌握 Deep Agents 的内置文件操作能力 | `python demos/lesson20/example_2.py` |
| 3 | **示例 3：内置规划工具 write_todos** | 掌握 Deep Agents 的任务规划能力 | `python demos/lesson20/example_3.py` |
| 4 | **示例 4：内置子代理 task 工具** | 理解 Deep Agents 的子代理委托机制 | `python demos/lesson20/example_4.py` |
| 5 | **示例 5：综合实战 - 完整 Deep Agent 工作流** | 综合运用所有 Deep Agents 能力 | `python demos/lesson20/example_5.py` |

## 示例 1：Deep Agents 框架定位

::: info 示例说明
**目标**：理解 Deep Agents 与 create_agent 的区别

**要点**：
- Deep Agents 的设计理念
- 与普通 Agent 的核心差异
- 适用场景分析
:::

**单独运行此示例**（共 120 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson20/example_1.py
```

<<< @/../demos/lesson20/example_1.py

## 示例 2：内置文件系统工具

::: info 示例说明
**目标**：掌握 Deep Agents 的内置文件操作能力

**要点**：
- ls: 列出目录内容
- read_file: 读取文件
- write_file: 写入文件
- edit_file: 编辑文件
- glob: 文件搜索
- grep: 内容搜索
- Checkpointer 保持文件状态
:::

**单独运行此示例**（共 110 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson20/example_2.py
```

<<< @/../demos/lesson20/example_2.py

## 示例 3：内置规划工具 write_todos

::: info 示例说明
**目标**：掌握 Deep Agents 的任务规划能力

**要点**：
- write_todos 工具的使用
- 任务分解和跟踪
- 任务状态管理（pending/in_progress/completed）
:::

**单独运行此示例**（共 115 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson20/example_3.py
```

<<< @/../demos/lesson20/example_3.py

## 示例 4：内置子代理 task 工具

::: info 示例说明
**目标**：理解 Deep Agents 的子代理委托机制

**要点**：
- task 工具的使用
- 子代理上下文隔离
- 结果汇总模式
:::

**单独运行此示例**（共 88 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson20/example_4.py
```

<<< @/../demos/lesson20/example_4.py

## 示例 5：综合实战 - 完整 Deep Agent 工作流

::: info 示例说明
**目标**：综合运用所有 Deep Agents 能力

**要点**：
- 文件系统 + 规划 + 子代理协同
- 完整的研究到报告流程
- Langfuse 追踪观察
:::

**单独运行此示例**（共 97 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson20/example_5.py
```

<<< @/../demos/lesson20/example_5.py
