---
title: "Lesson 13: 持久化与流式输出"
description: "掌握 LangGraph 的检查点持久化、流式输出和事件流"
outline: [2, 3]
---

# Lesson 13：持久化与流式输出

<LessonHeader slug="lesson13" stage="第四阶段：LangGraph 深度掌握" module-code="4.3" difficulty="进阶" duration="约 35 分钟" :demo-count="5" source-file="lesson13_langgraph_streaming.py" prerequisite="L12 LangGraph 高级用法" prerequisite-link="/lessons/lesson12" :apis="[&quot;stream_mode=&#x27;values&#x27;&quot;, &quot;stream_mode=&#x27;updates&#x27;&quot;, &quot;stream_mode=&#x27;messages&#x27;&quot;, &quot;get_stream_writer&quot;]" />

## 核心概念导读

AI 应用的等待时间通常较长，良好的流式体验直接决定产品质感。本课系统对比 LangGraph 的多种流式模式：节点状态更新（updates）、完整快照（values）、逐 Token 输出（messages）以及自定义进度事件（custom）。

::: tip 本课学习目标与知识点
**学习目标**：掌握 LangGraph 的检查点持久化、流式输出和事件流

**核心知识点**：
- 检查点持久化（PostgresSaver）
- 流式输出（astream_events）
- 事件流处理
- 实时更新
- 中断与恢复（interrupt_before）
- 程序重启后恢复执行
- 前端集成模式
- create_agent vs StateGraph 范式转换
:::

## 架构与执行脉络

```text
graph.stream(input, stream_mode=[...])
  ├── 'updates'  ─▶ 每个节点执行完推送增量 diff（适合展示步骤进度）
  ├── 'messages' ─▶ 实时推送 LLM token（适合打字机效果）
  └── 'custom'   ─▶ 通过 get_stream_writer() 推送自定义业务进度
```

## 本课 Demo 列表

> 原始完整文件 `lesson13_langgraph_streaming.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：检查点持久化 - PostgresSaver** | 掌握使用 PostgresSaver 实现对话状态持久化 | `python demos/lesson13/example_1.py` |
| 2 | **示例 2：流式输出 - astream** | 掌握 LangGraph 的流式输出能力 | `python demos/lesson13/example_2.py` |
| 3 | **示例 3：事件流 - astream_events** | 掌握使用事件流监控 Agent 执行过程 | `python demos/lesson13/example_3.py` |
| 4 | **示例 4：实时更新 - 中断与恢复** | 掌握 LangGraph 的中断和恢复机制 | `python demos/lesson13/example_4.py` |
| 5 | **示例 5：检查点持久化 - 程序重启后恢复** | 演示 checkpoint 持久化的真实价值 | `python demos/lesson13/example_5.py` |

## 示例 1：检查点持久化 - PostgresSaver

::: info 示例说明
**目标**：掌握使用 PostgresSaver 实现对话状态持久化

**要点**：
- PostgresSaver 在 PostgreSQL 中持久化检查点
- 使用 thread_id 区分不同对话
- 中断后恢复对话状态
:::

**单独运行此示例**（共 298 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson13/example_1.py
```

<<< @/../demos/lesson13/example_1.py

## 示例 2：流式输出 - astream

::: info 示例说明
**目标**：掌握 LangGraph 的流式输出能力

**要点**：
- stream() 同步流式
- stream_mode 参数详解
- 实时获取生成内容
:::

**单独运行此示例**（共 148 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson13/example_2.py
```

<<< @/../demos/lesson13/example_2.py

## 示例 3：事件流 - astream_events

::: info 示例说明
**目标**：掌握使用事件流监控 Agent 执行过程

**要点**：
- astream_events() 方法
- 不同类型的事件处理
- 实时监控工具调用和模型输出
:::

**单独运行此示例**（共 187 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson13/example_3.py
```

<<< @/../demos/lesson13/example_3.py

## 示例 4：实时更新 - 中断与恢复

::: info 示例说明
**目标**：掌握 LangGraph 的中断和恢复机制

**要点**：
- interrupt_before / interrupt_after
- 人工审批流程
- 修改状态后继续执行
:::

**单独运行此示例**（共 232 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson13/example_4.py
```

<<< @/../demos/lesson13/example_4.py

## 示例 5：检查点持久化 - 程序重启后恢复

::: info 示例说明
**目标**：演示 checkpoint 持久化的真实价值

**要点**：
- 程序中断后状态保存在 PostgreSQL
- 重启程序可以恢复到中断点
- get_state() 检查当前状态
- 从中断点继续执行
:::

**单独运行此示例**（共 268 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson13/example_5.py
```

<<< @/../demos/lesson13/example_5.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 前端同时需要“步骤状态”和“打字机文本”时，可以直接传 `stream_mode=['updates', 'messages']` 一次订阅多种事件流。
- 在异步 Web 框架（FastAPI / SSE）中，优先使用 `astream()` 避免阻塞事件循环。
:::

<LessonChecklist slug="lesson13" :items="[&quot;能说清 `values`、`updates`、`messages`、`custom` 四种流式模式的区别&quot;, &quot;掌握在节点内部用 `get_stream_writer()` 向上游推送自定义进度事件&quot;, &quot;了解如何把 LangGraph 流式输出对接到前端 SSE 界面&quot;]" challenge="在一个多节点图中启用 `stream_mode=[&#x27;updates&#x27;, &#x27;custom&#x27;]`，在耗时节点中分 3 次推送 30% / 60% / 100% 进度提示。" />
