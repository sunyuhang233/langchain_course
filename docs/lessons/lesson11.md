---
title: "Lesson 11: LangGraph 基础"
description: "掌握 LangGraph 图 API 的核心概念"
outline: [2, 3]
---

# Lesson 11：LangGraph 基础

<LessonHeader slug="lesson11" stage="第四阶段：LangGraph 深度掌握" module-code="4.1" difficulty="进阶" duration="约 35 分钟" :demo-count="5" source-file="lesson11_langgraph_basics.py" prerequisite="L09 短期记忆" prerequisite-link="/lessons/lesson09" :apis="[&quot;StateGraph&quot;, &quot;START&quot;, &quot;END&quot;, &quot;add_node&quot;, &quot;add_edge&quot;, &quot;add_conditional_edges&quot;, &quot;TypedDict&quot;]" />

## 核心概念导读

当你不再满足于黑盒式的 `create_agent`，就需要 LangGraph 来精准掌控每一步执行流。本课从零构建状态图（StateGraph）：定义全局共享 State、编写 Node 节点函数、用普通边和条件边编排分支与循环。

::: tip 本课学习目标与知识点
**学习目标**：掌握 LangGraph 图 API 的核心概念

**核心知识点**：
- 节点（Nodes）与边（Edges）
- 状态图（StateGraph）
- 消息图（MessageGraph）
- Thinking in LangGraph
- 状态定义：Annotated + Reducer
- 节点部分更新语义
- MessagesState 内置结构
:::

## 架构与执行脉络

```text
START ─▶ [Node A: 意图识别]
              │ (Conditional Edge)
      ┌───────┴───────┐
      ▼               ▼
[Node B: 查库]   [Node C: 直接回答]
      └───────┬───────┘
              ▼
             END
```

## 本课 Demo 列表

> 原始完整文件 `lesson11_langgraph_basics.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：最简图 - Hello World** | 理解 LangGraph 图的基本结构 | `python demos/lesson11/example_1.py` |
| 2 | **示例 2：条件边 - 分支逻辑** | 掌握条件路由 | `python demos/lesson11/example_2.py` |
| 3 | **示例 3：消息图 - 对话流程** | 使用 MessagesState 构建对话图 | `python demos/lesson11/example_3.py` |
| 4 | **示例 4：多节点流水线** | 构建多步骤处理流水线 | `python demos/lesson11/example_4.py` |
| 5 | **示例 5：综合实战 - 客服路由系统** | 创建完整的客服路由图 | `python demos/lesson11/example_5.py` |

## 示例 1：最简图 - Hello World

::: info 示例说明
**目标**：理解 LangGraph 图的基本结构

**要点**：
- StateGraph 创建
- 添加节点
- 添加边
- 编译和运行
:::

**单独运行此示例**（共 152 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson11/example_1.py
```

<<< @/../demos/lesson11/example_1.py

## 示例 2：条件边 - 分支逻辑

::: info 示例说明
**目标**：掌握条件路由

**要点**：
- 条件边（Conditional Edges）
- 动态路由
- 分支逻辑
:::

**单独运行此示例**（共 117 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson11/example_2.py
```

<<< @/../demos/lesson11/example_2.py

## 示例 3：消息图 - 对话流程

::: info 示例说明
**目标**：使用 MessagesState 构建对话图

**要点**：
- MessagesState
- 多轮对话
- 消息历史
:::

**单独运行此示例**（共 80 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson11/example_3.py
```

<<< @/../demos/lesson11/example_3.py

## 示例 4：多节点流水线

::: info 示例说明
**目标**：构建多步骤处理流水线

**要点**：
- 节点串联
- 数据流转
- 状态累积
:::

**单独运行此示例**（共 91 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson11/example_4.py
```

<<< @/../demos/lesson11/example_4.py

## 示例 5：综合实战 - 客服路由系统

::: info 示例说明
**目标**：创建完整的客服路由图

**要点**：
- 复杂图结构
- 多条件路由
- 节点组合
- 生产级实现
:::

**单独运行此示例**（共 135 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson11/example_5.py
```

<<< @/../demos/lesson11/example_5.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- Node 函数只需返回**需要更新的字段字典**，而不是覆盖整个 State；列表字段若想追加而非覆盖，必须使用 `Annotated[list, add_messages]` 或 `operator.add` Reducer。
- 编写循环边时务必保证条件边存在通往 `END` 的退出路径，防止无限循环。
:::

<LessonChecklist slug="lesson11" :items="[&quot;理解 LangGraph 的三大核心要素：State（状态）、Node（节点）、Edge（边）&quot;, &quot;掌握 Reducer（如 `add_messages`）如何合并节点返回的状态增量&quot;, &quot;能独立用 `add_conditional_edges` 实现条件分支与循环回退&quot;]" challenge="在 `StateGraph` 中加一个计数器字段 `attempts`，当校验节点判定输出不合格时自动回退重试，最多重试 2 次后强制结束。" />
