---
title: "Lesson 20: Deep Agents 概述"
description: "理解 Deep Agents 框架定位与核心能力，掌握 create_deep_agent 的使用"
outline: [2, 3]
---

# Lesson 20：Deep Agents 概述

<LessonHeader slug="lesson20" stage="第六阶段：Deep Agents 框架" module-code="6.1" difficulty="架构" duration="约 35 分钟" :demo-count="5" source-file="lesson20_deepagents_overview.py" prerequisite="L19 自定义工作流" prerequisite-link="/lessons/lesson19" :apis="[&quot;create_deep_agent&quot;, &quot;Planning (Todo)&quot;, &quot;Virtual Filesystem&quot;, &quot;Deep Research&quot;]" />

## 核心概念导读

进入第六阶段 **Deep Agents 框架**！面对“写一份深度调研报告”或“重构一个代码仓库”这类长链路、多步骤复杂任务，普通 ReAct Agent 很容易走着走着就忘了全局目标。Deep Agents 内置了任务规划（Planning）、文件系统卸载上下文和子代理委托三大支柱。

::: tip 本课学习目标与知识点
**学习目标**：理解 Deep Agents 框架定位与核心能力，掌握 create_deep_agent 的使用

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

## 架构与执行脉络

```text
复杂长程任务 ─▶ [自动拆解 Todo 计划]
                      │
         ┌────────────┼────────────┐
         ▼            ▼            ▼
   [读写文件落盘]  [子代理并行调研]  [汇总撰写长报告]
```

## 本课 Demo 列表

> 原始完整文件 `lesson20_deepagents_overview.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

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

## 常见踩坑与排错指南

::: warning 实战避坑提示
- Deep Agents 往往会连续执行多轮规划和文件操作，建议先用小规模任务和明确的退出目标测试，观察 Token 消耗。
- 运行本阶段前请确保已安装 `deepagents` 包（`pip install -U deepagents`）。
:::

<LessonChecklist slug="lesson20" :items="[&quot;理解 Deep Agents 相比普通 ReAct Agent 的三大核心增强（规划、文件系统、子代理）&quot;, &quot;掌握 `create_deep_agent` 的基础初始化与运行方式&quot;, &quot;明白为什么把中间调研产物写入“文件”能显著提升长任务稳定性&quot;]" challenge="给 Deep Agent 下达一个 3 步研究任务（如对比 3 个 Python Web 框架并输出 Markdown 表格），观察它如何拆解计划并逐步推进。" />
