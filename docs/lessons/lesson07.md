---
title: "Lesson 07: SQL Agent"
description: "掌握 SQL Agent 的构建和使用"
outline: [2, 3]
---

# Lesson 07：SQL Agent

<Badge type="tip" text="第二阶段：LangChain 核心应用" /> <Badge type="info" text="模块 2.3" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握 SQL Agent 的构建和使用

**核心知识点**：
- SQLDatabase 组件
- SQLDatabaseToolkit
- 数据库连接与安全
- Human-in-the-loop 审核
- 真实的 SQL Agent 实现
:::

> 原始完整文件：`lesson07_sql_agent.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：真实 SQLDatabase 与基础查询** | 理解 LangChain SQLDatabase 组件 | `python demos/lesson07/example_1.py` |
| 2 | **示例 2：手动封装 SQL 工具与权限控制** | 掌握如何自定义 SQL 工具 | `python demos/lesson07/example_2.py` |
| 3 | **示例 3：数据分析 Agent** | 创建能进行数据分析的 SQL Agent | `python demos/lesson07/example_3.py` |
| 4 | **示例 4：多数据源整合 - BI Agent** | 创建多数据库整合的商业智能 Agent | `python demos/lesson07/example_4.py` |
| 5 | **示例 5：Human-in-the-loop 审核（真实 LangGraph 实现）** | 使用 LangGraph interrupt 机制实现人工审核 | `python demos/lesson07/example_5.py` |

## 示例 1：真实 SQLDatabase 与基础查询

::: info 示例说明
**目标**：理解 LangChain SQLDatabase 组件

**要点**：
- SQLDatabase 初始化
- table_info 查看表结构
- 安全执行 SQL 查询
:::

**单独运行此示例**（共 185 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson07/example_1.py
```

<<< @/../demos/lesson07/example_1.py

## 示例 2：手动封装 SQL 工具与权限控制

::: info 示例说明
**目标**：掌握如何自定义 SQL 工具

**要点**：
- 手动创建查询工具
- SQL 注入防护
- 只读访问控制
- 查询结果格式化
:::

**单独运行此示例**（共 179 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson07/example_2.py
```

<<< @/../demos/lesson07/example_2.py

## 示例 3：数据分析 Agent

::: info 示例说明
**目标**：创建能进行数据分析的 SQL Agent

**要点**：
- SQL 聚合查询（COUNT, SUM, AVG, GROUP BY）
- 多表 JOIN 查询
- 统计分析
:::

**单独运行此示例**（共 190 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson07/example_3.py
```

<<< @/../demos/lesson07/example_3.py

## 示例 4：多数据源整合 - BI Agent

::: info 示例说明
**目标**：创建多数据库整合的商业智能 Agent

**要点**：
- 多个 SQLDatabase 实例
- 跨库查询
- 业务指标计算
:::

**单独运行此示例**（共 155 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson07/example_4.py
```

<<< @/../demos/lesson07/example_4.py

## 示例 5：Human-in-the-loop 审核（真实 LangGraph 实现）

::: info 示例说明
**目标**：使用 LangGraph interrupt 机制实现人工审核

**要点**：
- interrupt_before 机制
- 暂停/继续执行流程
- 人工审核决策（真实 input 交互）
- 审核拒绝时返回 AIMessage
:::

**单独运行此示例**（共 234 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson07/example_5.py
```

<<< @/../demos/lesson07/example_5.py
