---
title: "Lesson 09: 短期记忆"
description: "掌握短期记忆（会话内记忆）的实现"
outline: [2, 3]
---

# Lesson 09：短期记忆

<LessonHeader slug="lesson09" stage="第三阶段：记忆系统" module-code="3.1" difficulty="进阶" duration="约 30 分钟" :demo-count="6" source-file="lesson09_short_term_memory.py" prerequisite="L05 Agent 基础" prerequisite-link="/lessons/lesson05" :apis="[&quot;InMemorySaver&quot;, &quot;SqliteSaver&quot;, &quot;thread_id&quot;, &quot;trim_messages&quot;, &quot;RemoveMessage&quot;]" />

## 核心概念导读

没有记忆的 Agent 每句话都是“初次见面”。本课聚焦线程级（Thread-scoped）短期记忆：如何借助 Checkpointer 按 `thread_id` 自动保存多轮对话，以及当对话超过上下文窗口时如何通过裁剪（Trim）或摘要（Summarize）优雅瘦身。

::: tip 本课学习目标与知识点
**学习目标**：掌握短期记忆（会话内记忆）的实现

**核心知识点**：
- 对话历史管理
- Checkpointer 基础
- 会话状态维护
- 记忆生命周期
- thread_id 详解
- checkpointer= 参数详解
:::

## 架构与执行脉络

```text
第 1 轮 (thread_id='u1') ─▶ Checkpointer 保存状态快照
                                      │
第 2 轮 (thread_id='u1') ─▶ 自动恢复历史 ─▶ [超长裁剪/摘要] ─▶ LLM 推理
```

## 本课 Demo 列表

> 原始完整文件 `lesson09_short_term_memory.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：基础记忆 - 多轮对话** | 理解短期记忆的基本用法 | `python demos/lesson09/example_1.py` |
| 2 | **示例 2：多会话隔离** | 掌握不同会话的记忆隔离 | `python demos/lesson09/example_2.py` |
| 3 | **示例 3：对话摘要与记忆优化** | 优化长对话的记忆管理 | `python demos/lesson09/example_3.py` |
| 4 | **示例 4：任务状态追踪** | 使用自定义 State + Command 追踪任务进度 | `python demos/lesson09/example_4.py` |
| 5 | **示例 5：综合实战 - 预约管理系统** | 创建带记忆的预约管理 Agent | `python demos/lesson09/example_5.py` |
| 6 | **示例 6：持久化短期记忆（PostgresSaver）** | 演示生产级 Checkpointer——进程重启后对话记忆不丢失 | `python demos/lesson09/example_6.py` |

## 示例 1：基础记忆 - 多轮对话

::: info 示例说明
**目标**：理解短期记忆的基本用法

**要点**：
- InMemorySaver 的使用
- thread_id 的作用
- 对话连续性
:::

**单独运行此示例**（共 99 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson09/example_1.py
```

<<< @/../demos/lesson09/example_1.py

## 示例 2：多会话隔离

::: info 示例说明
**目标**：掌握不同会话的记忆隔离

**要点**：
- thread_id 隔离
- 并发会话管理
- 会话切换
:::

**单独运行此示例**（共 92 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson09/example_2.py
```

<<< @/../demos/lesson09/example_2.py

## 示例 3：对话摘要与记忆优化

::: info 示例说明
**目标**：优化长对话的记忆管理

**要点**：
- 对话长度管理
- 消息压缩
- 关键信息提取
:::

**单独运行此示例**（共 84 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson09/example_3.py
```

<<< @/../demos/lesson09/example_3.py

## 示例 4：任务状态追踪

::: info 示例说明
**目标**：使用自定义 State + Command 追踪任务进度

**要点**：
- 自定义 AgentState 扩展
- 工具通过 Command 更新 State
- 中间件追踪状态变化
- 多轮对话中状态的持续
:::

**单独运行此示例**（共 160 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson09/example_4.py
```

<<< @/../demos/lesson09/example_4.py

## 示例 5：综合实战 - 预约管理系统

::: info 示例说明
**目标**：创建带记忆的预约管理 Agent

**要点**：
- 多轮对话收集信息
- 状态维护
- 完整的短期记忆应用
:::

**单独运行此示例**（共 109 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson09/example_5.py
```

<<< @/../demos/lesson09/example_5.py

## 示例 6：持久化短期记忆（PostgresSaver）

::: info 示例说明
**目标**：演示生产级 Checkpointer——进程重启后对话记忆不丢失

**要点**：
- PostgresSaver 初始化与 setup()
- 与 InMemorySaver 的对比
- thread_id 隔离 + 持久化
- 生产环境配置
:::

**单独运行此示例**（共 124 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson09/example_6.py
```

<<< @/../demos/lesson09/example_6.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 调用时忘记传 `config={'configurable': {'thread_id': '...'}}`，会导致 Checkpointer 无法关联历史对话。
- 裁剪历史消息时，千万不能把成对的 `AIMessage(tool_calls)` 和 `ToolMessage` 拆散，否则多数模型 API 会直接报 400 参数错误。
:::

<LessonChecklist slug="lesson09" :items="[&quot;理解 `thread_id` 在多用户并发会话隔离中的核心作用&quot;, &quot;掌握 `InMemorySaver` 与数据库持久化 Checkpointer 的切换方式&quot;, &quot;知道如何处理超长对话历史（裁剪、删除或生成摘要）&quot;]" challenge="使用两个不同的 `thread_id` 同时与同一个 Agent 对话，验证两个会话的记忆完全隔离互不串味。" />
