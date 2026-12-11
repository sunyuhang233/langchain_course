---
title: "Lesson 05: Agent 基础"
description: "掌握 Agent 架构和 create_agent API"
outline: [2, 3]
---

# Lesson 05：Agent 基础

<LessonHeader slug="lesson05" stage="第二阶段：LangChain 核心应用" module-code="2.1" difficulty="实战" duration="约 30 分钟" :demo-count="5" source-file="lesson05_agent_basics.py" prerequisite="L04 提示词与中间件" prerequisite-link="/lessons/lesson04" :apis="[&quot;create_agent&quot;, &quot;ReAct&quot;, &quot;response_format&quot;, &quot;AgentState&quot;]" />

## 核心概念导读

正式进入 LangChain 核心应用阶段！本课系统剖析 Agent 的核心工作循环——ReAct（Reason + Act），带你理解 Agent 如何自主拆解任务、决定何时调用工具、何时停止循环，以及如何在 Agent 中管理结构化输出与自定义状态。

::: tip 本课学习目标与知识点
**学习目标**：掌握 Agent 架构和 create_agent API

**核心知识点**：
- Agent 概念与架构
- create_agent 详细用法
- ReAct Agent 模式
- Agent 状态管理
- 工具调用（Tool Calls）机制详解
:::

## 架构与执行脉络

```text
Thought (推理下一步) ─▶ Action (调用工具) ─▶ Observation (观察结果)
        ▲                                              │
        └──────────── 信息不足？继续下一轮循环 ──────────┘
                               │ 达成目标
                               ▼
                        Final Answer
```

## 本课 Demo 列表

> 原始完整文件 `lesson05_agent_basics.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：Agent 架构深度解析** | 理解 Agent 的内部工作原理 | `python demos/lesson05/example_1.py` |
| 2 | **示例 2：create_agent 参数详解** | 掌握 create_agent 的所有关键参数 | `python demos/lesson05/example_2.py` |
| 3 | **示例 3：ReAct 模式深度理解** | 深入理解 Reasoning + Acting 模式 | `python demos/lesson05/example_3.py` |
| 4 | **示例 4：Agent 状态管理** | 掌握 Agent 状态的读取和修改 | `python demos/lesson05/example_4.py` |
| 5 | **示例 5：综合实战 - 研究助手 Agent** | 创建完整的研究助手 Agent | `python demos/lesson05/example_5.py` |

## 示例 1：Agent 架构深度解析

::: info 示例说明
**目标**：理解 Agent 的内部工作原理

**要点**：
- Agent 的执行流程
- ReAct 模式详解
- 消息流转过程
:::

**单独运行此示例**（共 100 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_1.py
```

<<< @/../demos/lesson05/example_1.py

## 示例 2：create_agent 参数详解

::: info 示例说明
**目标**：掌握 create_agent 的所有关键参数

**要点**：
- model：模型配置
- tools：工具列表
- system_prompt：系统提示
- middleware：中间件
- name：Agent 名称
:::

**单独运行此示例**（共 84 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_2.py
```

<<< @/../demos/lesson05/example_2.py

## 示例 3：ReAct 模式深度理解

::: info 示例说明
**目标**：深入理解 Reasoning + Acting 模式

**要点**：
- Reasoning：推理步骤
- Acting：行动（工具调用）
- Observation：观察结果
- 循环直到完成
:::

**单独运行此示例**（共 186 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_3.py
```

<<< @/../demos/lesson05/example_3.py

## 示例 4：Agent 状态管理

::: info 示例说明
**目标**：掌握 Agent 状态的读取和修改

**要点**：
- 访问 Agent 内部状态
- 自定义状态字段
- 状态持久化基础
:::

**单独运行此示例**（共 116 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_4.py
```

<<< @/../demos/lesson05/example_4.py

## 示例 5：综合实战 - 研究助手 Agent

::: info 示例说明
**目标**：创建完整的研究助手 Agent

**要点**：
- 多工具协作
- 状态管理
- 错误处理
- 完整的 ReAct 流程
:::

**单独运行此示例**（共 128 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_5.py
```

<<< @/../demos/lesson05/example_5.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- Agent 陷入死循环反复调用同一个工具：通常是工具返回信息太模糊或系统提示词缺少“何时停止”的明确约束，建议设置 `recursion_limit`。
- 简单确定性流程（固定 A -> B -> C）不要硬上 Agent，直接写普通链或代码更稳定、更省 Token。
:::

<LessonChecklist slug="lesson05" :items="[&quot;能用自己的话解释 ReAct 循环的三个关键步骤&quot;, &quot;掌握 `create_agent` 的核心参数（model、tools、system_prompt、response_format）&quot;, &quot;知道如何通过自定义状态字段在 Agent 执行过程中传递业务信息&quot;]" challenge="为本课的 Agent 设置一个清晰的 `response_format` 结构，要求它在完成多步工具查询后，同时输出“结论”和“参考来源列表”。" />
