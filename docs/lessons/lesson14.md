---
title: "Lesson 14: LangGraph 实战"
description: "通过实战项目掌握 LangGraph 的高级应用"
outline: [2, 3]
---

# Lesson 14：LangGraph 实战

<Badge type="tip" text="第四阶段：LangGraph 深度掌握" /> <Badge type="info" text="模块 4.4" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：通过实战项目掌握 LangGraph 的高级应用

**核心知识点**：
- 自定义 SQL Agent
- 复杂工作流编排
- 错误处理与容错
- 自定义 RAG Agent
- 生产级实现模式
:::

> 原始完整文件：`lesson14_langgraph_practice.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：自定义 SQL Agent** | 构建能执行 SQL 查询的数据分析 Agent | `python demos/lesson14/example_1.py` |
| 2 | **示例 2：复杂工作流编排** | 使用 LangGraph 编排多步骤的复杂工作流 | `python demos/lesson14/example_2.py` |
| 3 | **示例 3：错误处理与容错** | 掌握 LangGraph 中的错误处理最佳实践 | `python demos/lesson14/example_3.py` |
| 4 | **示例 4：基于 Milvus 的生产级 RAG Agent** | 掌握向量存储的基本使用 | `python demos/lesson14/example_4.py` |
| 5 | **示例 5：RAG + Agent 综合应用** | 掌握生产级 RAG 系统与 Agent 的结合应用 | `python demos/lesson14/example_5.py` |

## 示例 1：自定义 SQL Agent

::: info 示例说明
**目标**：构建能执行 SQL 查询的数据分析 Agent

**要点**：
- SQL 执行工具
- 表结构查询
- 安全限制（只读查询）
:::

**单独运行此示例**（共 159 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson14/example_1.py
```

<<< @/../demos/lesson14/example_1.py

## 示例 2：复杂工作流编排

::: info 示例说明
**目标**：使用 LangGraph 编排多步骤的复杂工作流

**要点**：
- 多节点工作流
- 条件分支
- 状态传递
:::

**单独运行此示例**（共 113 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson14/example_2.py
```

<<< @/../demos/lesson14/example_2.py

## 示例 3：错误处理与容错

::: info 示例说明
**目标**：掌握 LangGraph 中的错误处理最佳实践

**要点**：
- 工具内部错误处理
- Agent 级别错误恢复
- 降级策略
:::

**单独运行此示例**（共 98 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson14/example_3.py
```

<<< @/../demos/lesson14/example_3.py

## 示例 4：基于 Milvus 的生产级 RAG Agent

::: info 示例说明
**目标**：掌握向量存储的基本使用

**要点**：
- Milvus 向量数据库连接
- 文档存储（add_documents）
- 相似度搜索（similarity_search）
- Milvus:        P99 < 30ms
- Qdrant:        P99 < 50ms
- Weaviate:      P99 < 100ms
- pgvector:      P99 < 200ms (HNSW)
- Redis Stack:   P99 < 20ms
- Elasticsearch: P99 < 150ms
- Chroma:        P99 > 500ms (不推荐大规模)
:::

**单独运行此示例**（共 347 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson14/example_4.py
```

<<< @/../demos/lesson14/example_4.py

## 示例 5：RAG + Agent 综合应用

::: info 示例说明
**目标**：掌握生产级 RAG 系统与 Agent 的结合应用

**要点**：
- 文本切割策略（RecursiveCharacterTextSplitter）
- 重叠 chunk 保持上下文连续性
- 向量检索工具封装
- Agent 使用 RAG 工具回答问题
- 引用溯源
:::

**单独运行此示例**（共 356 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson14/example_5.py
```

<<< @/../demos/lesson14/example_5.py
