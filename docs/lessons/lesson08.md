---
title: "Lesson 08: 上下文工程"
description: "掌握上下文工程的核心概念和实践"
outline: [2, 3]
---

# Lesson 08：上下文工程

<Badge type="tip" text="第二阶段：LangChain 核心应用" /> <Badge type="info" text="模块 2.5" /> <Badge type="info" text="共 7 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握上下文工程的核心概念和实践

**核心知识点**：
- 静态运行时上下文
- 动态运行时上下文（State）
- 跨对话上下文（Store）
- 可变性与生命周期管理
- Checkpointer vs Store 架构对比
- Store API 详解
:::

> 原始完整文件：`lesson08_context_engineering.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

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
