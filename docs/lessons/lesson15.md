---
title: "Lesson 15: 多代理基础"
description: "掌握多代理系统的概念、架构和实现模式"
outline: [2, 3]
---

# Lesson 15：多代理基础

<LessonHeader slug="lesson15" stage="第五阶段：多代理系统" module-code="5.1" difficulty="架构" duration="约 35 分钟" :demo-count="6" source-file="lesson15_multi_agent_basics.py" prerequisite="L14 LangGraph 实战" prerequisite-link="/lessons/lesson14" :apis="[&quot;Supervisor&quot;, &quot;Subagent&quot;, &quot;Tool Delegation&quot;, &quot;Multi-Agent&quot;]" />

## 核心概念导读

当单个 Agent 需要挂载几十个工具、兼顾完全不同的领域指令时，Prompt 会变得臃肿、工具选型准确率断崖下跌。本课开启多代理（Multi-Agent）架构，学习最经典的 **主控 + 子代理（Supervisor / Subagents）** 模式，实现职责解耦与任务委托。

::: tip 本课学习目标与知识点
**学习目标**：掌握多代理系统的概念、架构和实现模式

**核心知识点**：
- 独立 Agent 与子 Agent 的区别
- 个人助理案例：多专家协作
- 真正的子代理模式：主代理调用子代理
- 异步子代理调用
- 并行执行与结果聚合
- ainvoke() 异步调用
- Checkpointer 模式：继承 vs 持续对话
:::

## 架构与执行脉络

```text
                ┌─▶ [日程子代理] (日历/提醒工具)
用户 ─▶ [主控助理] ─▶ [邮件子代理] (收发邮件工具)
                └─▶ [搜索子代理] (联网检索工具)
```

## 本课 Demo 列表

> 原始完整文件 `lesson15_multi_agent_basics.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：多代理架构概念与实现模式** | 理解多代理系统的基本概念和架构 | `python demos/lesson15/example_1.py` |
| 2 | **示例 2：个人助理案例 - 多专家协作** | 构建一个由多个专家代理组成的个人助理系统 | `python demos/lesson15/example_2.py` |
| 3 | **示例 3：真正的子代理模式 - 主代理调用子代理** | 掌握真正的子代理模式实现 | `python demos/lesson15/example_3.py` |
| 4 | **示例 4：异步子代理调用** | 掌握使用 asyncio 并行调用多个子代理 | `python demos/lesson15/example_4.py` |
| 5 | **示例 5：真正的子代理模式 - 主代理协调多领域评审** | 掌握真正的子代理模式，主代理作为协调者调用子代理 | `python demos/lesson15/example_5.py` |
| 6 | **补充示例：子代理 Checkpointing 模式说明** | 理解子代理的持久化模式选择 | `python demos/lesson15/example_checkpointing.py` |

## 示例 1：多代理架构概念与实现模式

::: info 示例说明
**目标**：理解多代理系统的基本概念和架构

**要点**：
- 什么是多代理系统
- 独立 agent 与子 agent 的区别
- 何时需要多 agent 架构
:::

**单独运行此示例**（共 235 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson15/example_1.py
```

<<< @/../demos/lesson15/example_1.py

## 示例 2：个人助理案例 - 多专家协作

::: info 示例说明
**目标**：构建一个由多个专家代理组成的个人助理系统

**要点**：
- 多专家代理设计
- 任务路由分发
- 结果聚合与呈现
:::

**单独运行此示例**（共 206 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson15/example_2.py
```

<<< @/../demos/lesson15/example_2.py

## 示例 3：真正的子代理模式 - 主代理调用子代理

::: info 示例说明
**目标**：掌握真正的子代理模式实现

**要点**：
- 子代理的创建与封装
- 用@tool 包装子代理的 invoke 方法
- 主代理调用子代理（而非普通工具函数）
- PostgresSaver 持久化存储
:::

**单独运行此示例**（共 247 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson15/example_3.py
```

<<< @/../demos/lesson15/example_3.py

## 示例 4：异步子代理调用

::: info 示例说明
**目标**：掌握使用 asyncio 并行调用多个子代理

**要点**：
- asyncio.gather 并行执行
- 异步工具调用
- 结果收集
:::

**单独运行此示例**（共 211 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson15/example_4.py
```

<<< @/../demos/lesson15/example_4.py

## 示例 5：真正的子代理模式 - 主代理协调多领域评审

::: info 示例说明
**目标**：掌握真正的子代理模式，主代理作为协调者调用子代理

**要点**：
- 子代理的创建与封装
- 用@tool 包装子代理的 invoke 方法
- 主代理调用子代理（而非外部代码直接调用）
- 异步子代理调用与结果聚合
:::

**单独运行此示例**（共 359 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson15/example_5.py
```

<<< @/../demos/lesson15/example_5.py

## 补充示例：子代理 Checkpointing 模式说明

::: info 示例说明
**目标**：理解子代理的持久化模式选择

**要点**：
- 继承 Checkpointer 模式（默认）
- 持续对话模式（checkpointer=True）
- 状态可见性
:::

**单独运行此示例**（共 93 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson15/example_checkpointing.py
```

<<< @/../demos/lesson15/example_checkpointing.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 子代理数量并非越多越好：每个子代理都意味着额外的 LLM 调用延迟和 Token 开销，只有当工具集/上下文边界清晰时才拆分。
- 主控代理调用子代理的描述必须明确边界（什么场景归谁管），否则容易出现主控重复委托或踢皮球。
:::

<LessonChecklist slug="lesson15" :items="[&quot;理解单 Agent 遇到瓶颈时，为什么要演进到多代理架构&quot;, &quot;掌握将专职子代理封装为主控代理可调用工具的设计模式&quot;, &quot;能够平衡多代理的“上下文隔离收益”与“额外调用延迟成本”&quot;]" challenge="在个人助理示例中新增一个“翻译专家子代理”，当用户需求同时包含“查日程 + 翻译成英文发邮件”时，观察主控如何编排协作。" />
