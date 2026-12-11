---
title: "Lesson 09: 短期记忆"
description: "掌握短期记忆（会话内记忆）的实现"
outline: [2, 3]
---

# Lesson 09：短期记忆

<Badge type="tip" text="第三阶段：记忆系统" /> <Badge type="info" text="模块 3.1" /> <Badge type="info" text="共 6 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握短期记忆（会话内记忆）的实现

**核心知识点**：
- 对话历史管理
- Checkpointer 基础
- 会话状态维护
- 记忆生命周期
- thread_id 详解
- checkpointer= 参数详解
:::

> 原始完整文件：`lesson09_short_term_memory.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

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
