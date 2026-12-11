---
title: "Lesson 08: 上下文工程"
description: "掌握上下文工程的核心概念和实践"
outline: [2, 3]
---

# Lesson 08：上下文工程

<LessonHeader slug="lesson08" stage="第二阶段：LangChain 核心应用" module-code="2.5" difficulty="实战" duration="约 40 分钟" :demo-count="7" source-file="lesson08_context_engineering.py" prerequisite="L04 提示词与中间件" prerequisite-link="/lessons/lesson04" :apis="[&quot;Runtime&quot;, &quot;context_schema&quot;, &quot;ToolRuntime&quot;, &quot;InMemoryStore&quot;, &quot;State&quot;]" />

## 核心概念导读

Context Engineering（上下文工程）是决定复杂 Agent 成败的关键能力：在恰当的时机，把恰当的信息精准喂给模型。本课系统梳理三类上下文：不可变的静态运行时上下文、随轮次变化的动态 State，以及跨会话持久化的 Store。

::: tip 本课学习目标与知识点
**学习目标**：掌握上下文工程的核心概念和实践

**核心知识点**：
- 静态运行时上下文
- 动态运行时上下文（State）
- 跨对话上下文（Store）
- 可变性与生命周期管理
- Checkpointer vs Store 架构对比
- Store API 详解
:::

## 架构与执行脉络

```text
┌─ 静态上下文 (Runtime Context)：user_id / 租户配置 / 权限（单次运行不变）
├─ 动态状态 (Agent State)：对话消息 / 中间变量（随节点推进更新）
└─ 持久存储 (Store)：用户画像 / 历史偏好（跨线程长期保留）
```

## 本课 Demo 列表

> 原始完整文件 `lesson08_context_engineering.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：静态运行时上下文** | 理解静态上下文的概念和用途 | `python demos/lesson08/example_1.py` |
| 2 | **示例 2：动态运行时上下文（State）** | 掌握 State 的使用 | `python demos/lesson08/example_2.py` |
| 3 | **示例 3：跨对话上下文（Store）** | 掌握持久化存储的使用 | `python demos/lesson08/example_3.py` |
| 4 | **示例 4：上下文生命周期管理** | 理解不同上下文的生命周期 | `python demos/lesson08/example_4.py` |
| 5 | **示例 5：综合实战 - 个性化推荐系统** | 综合运用所有上下文概念 | `python demos/lesson08/example_5.py` |
| 6 | **示例 6：Store 持久化演示（SqliteStore）** | 演示真正的重启不丢失数据 | `python demos/lesson08/example_6.py` |
| 7 | **示例 7：Store 持久化演示（PostgreSQL）** | 演示使用生产级数据库作为 Store | `python demos/lesson08/example_7.py` |

## 示例 1：静态运行时上下文

::: info 示例说明
**目标**：理解静态上下文的概念和用途

**要点**：
- 定义上下文 Schema
- 传递上下文给 Agent
- 工具中访问上下文
:::

**单独运行此示例**（共 166 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson08/example_1.py
```

<<< @/../demos/lesson08/example_1.py

## 示例 2：动态运行时上下文（State）

::: info 示例说明
**目标**：掌握 State 的使用

**要点**：
- 读取 State
- 更新 State
- State 的生命周期
:::

**单独运行此示例**（共 140 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson08/example_2.py
```

<<< @/../demos/lesson08/example_2.py

## 示例 3：跨对话上下文（Store）

::: info 示例说明
**目标**：掌握持久化存储的使用

**要点**：
- Store 的读写
- 跨会话数据共享
- 用户偏好存储
:::

**单独运行此示例**（共 211 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson08/example_3.py
```

<<< @/../demos/lesson08/example_3.py

## 示例 4：上下文生命周期管理

::: info 示例说明
**目标**：理解不同上下文的生命周期

**要点**：
- Context：单次调用生命周期
- State：对话生命周期
- Store：永久生命周期
:::

**单独运行此示例**（共 131 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson08/example_4.py
```

<<< @/../demos/lesson08/example_4.py

## 示例 5：综合实战 - 个性化推荐系统

::: info 示例说明
**目标**：综合运用所有上下文概念

**要点**：
- 多层上下文整合
- 用户画像构建
- 个性化推荐
- 完整生产级实现
:::

**单独运行此示例**（共 154 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson08/example_5.py
```

<<< @/../demos/lesson08/example_5.py

## 示例 6：Store 持久化演示（SqliteStore）

::: info 示例说明
**目标**：演示真正的重启不丢失数据

**要点**：
- SqliteStore 初始化
- 数据持久化到硬盘
- 重启后数据依然存在
:::

**单独运行此示例**（共 132 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson08/example_6.py
```

<<< @/../demos/lesson08/example_6.py

## 示例 7：Store 持久化演示（PostgreSQL）

::: info 示例说明
**目标**：演示使用生产级数据库作为 Store

**要点**：
- PostgresStore 初始化
- 生产环境配置
- 与 SqliteStore 的对比
:::

**单独运行此示例**（共 145 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson08/example_7.py
```

<<< @/../demos/lesson08/example_7.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 不要把所有数据都塞进 State：State 会随 Checkpointer 序列化持久化，数据库连接、不可序列化对象应放在 Runtime Context 中。
- 在工具函数里读取上下文时，注意区分普通模型入参和运行时注入参数，避免把内部 ID 暴露给模型瞎编。
:::

<LessonChecklist slug="lesson08" :items="[&quot;能区分静态上下文（Context）、动态状态（State）与长期存储（Store）的生命周期&quot;, &quot;掌握通过 `context_schema` 传递租户/用户身份信息给 Prompt 和 Tool&quot;, &quot;理解上下文裁剪与按需注入对降低 Token 成本的作用&quot;]" challenge="为同一个 Agent 分别传入“新手用户”和“资深工程师”两种 Runtime Context，验证它是否自动切换回复深度和可用工具。" />
