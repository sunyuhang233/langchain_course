---
title: "Lesson 11: LangGraph 基础"
description: "掌握 LangGraph 图 API 的核心概念"
outline: [2, 3]
---

# Lesson 11：LangGraph 基础

<Badge type="tip" text="第四阶段：LangGraph 深度掌握" /> <Badge type="info" text="模块 4.1" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握 LangGraph 图 API 的核心概念

**核心知识点**：
- 节点（Nodes）与边（Edges）
- 状态图（StateGraph）
- 消息图（MessageGraph）
- Thinking in LangGraph
- 状态定义：Annotated + Reducer
- 节点部分更新语义
- MessagesState 内置结构
:::

> 原始完整文件：`lesson11_langgraph_basics.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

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
