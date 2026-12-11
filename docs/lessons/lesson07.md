---
title: "Lesson 07: SQL Agent"
description: "掌握 SQL Agent 的构建和使用"
outline: [2, 3]
---

# Lesson 07：SQL Agent

<LessonHeader slug="lesson07" stage="第二阶段：LangChain 核心应用" module-code="2.3" difficulty="实战" duration="约 35 分钟" :demo-count="5" source-file="lesson07_sql_agent.py" prerequisite="L05 Agent 基础" prerequisite-link="/lessons/lesson05" :apis="[&quot;SQLDatabase&quot;, &quot;SQLDatabaseToolkit&quot;, &quot;create_agent&quot;, &quot;HumanInTheLoopMiddleware&quot;]" />

## 核心概念导读

相比 RAG 处理非结构化文档，SQL Agent 让大模型直接与结构化业务数据库对话（Text-to-SQL）。本课带你连接数据库、让 Agent 自动查看表结构（Schema）、编写并校验 SQL、以及在执行敏感操作前加入人类审核（HITL）。

::: tip 本课学习目标与知识点
**学习目标**：掌握 SQL Agent 的构建和使用

**核心知识点**：
- SQLDatabase 组件
- SQLDatabaseToolkit
- 数据库连接与安全
- Human-in-the-loop 审核
- 真实的 SQL Agent 实现
:::

## 架构与执行脉络

```text
自然语言提问 ─▶ 查看表清单 (list_tables) ─▶ 获取表结构 (get_schema)
                                                    │
      结果汇总 ◀─ 执行查询 (query_sql) ◀─ [安全校验 / 人工审核] ◀─ 生成 SQL
```

## 本课 Demo 列表

> 原始完整文件 `lesson07_sql_agent.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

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

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 永远不要给 SQL Agent 直接分配生产库的写权限账号！务必使用 **只读账号（READ ONLY）** 并限制单次查询返回行数（如 `LIMIT 20`）。
- 表名/列名缺乏注释时，大模型很容易猜错字段含义；给关键表补充表注释或 Few-shot SQL 示例能大幅提升准确率。
:::

<LessonChecklist slug="lesson07" :items="[&quot;理解 SQL Agent 为什么必须先查表结构（Schema）再生成 SQL&quot;, &quot;掌握 `SQLDatabase` 和 `SQLDatabaseToolkit` 的基本用法&quot;, &quot;了解 SQL 注入防护、只读权限隔离和人工介入审批的重要性&quot;]" challenge="在 System Prompt 中增加一条规则：“所有查询必须附带 `LIMIT 5`，且禁止使用 `SELECT *`”，测试 Agent 是否严格遵守。" />
