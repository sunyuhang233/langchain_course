---
title: "Lesson 06: RAG 系统构建"
description: "掌握检索增强生成（RAG）的完整流程"
outline: [2, 3]
---

# Lesson 06：RAG 系统构建

<Badge type="tip" text="第二阶段：LangChain 核心应用" /> <Badge type="info" text="模块 2.2" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握检索增强生成（RAG）的完整流程

**核心知识点**：
- 文档加载与分块
- 嵌入模型与向量存储
- 检索器设计
- RAG Agent 实现
- 真实 VectorStore 与模拟检索的区别
:::

> 原始完整文件：`lesson06_rag_system.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：文档加载与分块** | 掌握文档处理的基础流程 | `python demos/lesson06/example_1.py` |
| 2 | **示例 2：真实向量存储 - OpenAIEmbeddings + Chroma** | 演示简洁的 RAG 流程 | `python demos/lesson06/example_2.py` |
| 3 | **示例 3：Chroma 详解 - 持久化、多集合、常用方法** | 深入学习 Chroma 向量数据库的核心功能 | `python demos/lesson06/example_3.py` |
| 4 | **示例 4：RAG 对话系统（集成 Chroma 与记忆）** | 构建带记忆的 RAG 对话系统，使用真实向量库 | `python demos/lesson06/example_4.py` |
| 5 | **示例 5：产品分析系统（真实 Chroma 检索）** | 创建基于向量检索的产品问答 Agent | `python demos/lesson06/example_5.py` |

## 示例 1：文档加载与分块

::: info 示例说明
**目标**：掌握文档处理的基础流程

**要点**：
- 创建文档对象
- 文本分块策略
- chunk_size 和 chunk_overlap 的影响
:::

**单独运行此示例**（共 130 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson06/example_1.py
```

<<< @/../demos/lesson06/example_1.py

## 示例 2：真实向量存储 - OpenAIEmbeddings + Chroma

::: info 示例说明
**目标**：演示简洁的 RAG 流程

**要点**：
- 文档 → 嵌入 → 向量存储 → 检索 → Agent
:::

**单独运行此示例**（共 245 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson06/example_2.py
```

<<< @/../demos/lesson06/example_2.py

## 示例 3：Chroma 详解 - 持久化、多集合、常用方法

::: info 示例说明
**目标**：深入学习 Chroma 向量数据库的核心功能

**要点**：
- 持久化存储
- 多集合管理
- 常用方法演示
- Chroma vs FAISS 对比
:::

**单独运行此示例**（共 384 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson06/example_3.py
```

<<< @/../demos/lesson06/example_3.py

## 示例 4：RAG 对话系统（集成 Chroma 与记忆）

::: info 示例说明
**目标**：构建带记忆的 RAG 对话系统，使用真实向量库

**要点**：
- 真实文档嵌入与存储 (Chroma)
- 多轮对话中的检索增强
- 上下文保持 (InMemorySaver)
:::

**单独运行此示例**（共 143 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson06/example_4.py
```

<<< @/../demos/lesson06/example_4.py

## 示例 5：产品分析系统（真实 Chroma 检索）

::: info 示例说明
**目标**：创建基于向量检索的产品问答 Agent

**要点**：
- 产品文档向量化
- 语义检索（不仅仅是关键词匹配）
- Agent 规划与多步检索
:::

**单独运行此示例**（共 132 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson06/example_5.py
```

<<< @/../demos/lesson06/example_5.py
