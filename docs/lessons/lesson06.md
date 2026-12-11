---
title: "Lesson 06: RAG 系统构建"
description: "掌握检索增强生成（RAG）的完整流程"
outline: [2, 3]
---

# Lesson 06：RAG 系统构建

<LessonHeader slug="lesson06" stage="第二阶段：LangChain 核心应用" module-code="2.2" difficulty="实战" duration="约 40 分钟" :demo-count="5" source-file="lesson06_rag_system.py" prerequisite="L05 Agent 基础" prerequisite-link="/lessons/lesson05" :apis="[&quot;Document&quot;, &quot;RecursiveCharacterTextSplitter&quot;, &quot;OpenAIEmbeddings&quot;, &quot;InMemoryVectorStore&quot;, &quot;create_agent&quot;]" />

## 核心概念导读

RAG（检索增强生成）是企业落地大模型最核心的架构模式，用来解决“模型不知道私有知识”和“胡说八道（幻觉）”两大痛点。本课完整打通离线索引（加载 -> 切分 -> 向量化 -> 入库）与在线检索生成（语义召回 -> RAG Agent 问答）全链路。

::: tip 本课学习目标与知识点
**学习目标**：掌握检索增强生成（RAG）的完整流程

**核心知识点**：
- 文档加载与分块
- 嵌入模型与向量存储
- 检索器设计
- RAG Agent 实现
- 真实 VectorStore 与模拟检索的区别
:::

## 架构与执行脉络

```text
【离线索引】原始文档 ─▶ 文本切分(Chunk) ─▶ Embedding 向量化 ─▶ 向量库
                                                                │
【在线问答】用户提问 ─▶ 问题向量化 ─▶ Top-K 相似度检索 ◀─────────┘
                                          │
                                          ▼
                           拼接参考片段 + Prompt ─▶ LLM 生成有据回答
```

## 本课 Demo 列表

> 原始完整文件 `lesson06_rag_system.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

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

## 常见踩坑与排错指南

::: warning 实战避坑提示
- `chunk_size` 太大容易引入噪声，太小容易截断上下文；中文技术文档一般从 `500~800` 字符 + `100` overlap 起步调优。
- Embedding 模型必须与检索时保持完全一致，更换 Embedding 模型后需要重新构建向量索引。
- 如果检索召回不到内容，先单独打印 `similarity_search` 的结果排查切分和相似度，再调 Prompt。
:::

<LessonChecklist slug="lesson06" :items="[&quot;能清晰区分 RAG 的“离线索引阶段”与“在线检索阶段”&quot;, &quot;理解 `chunk_size` 与 `chunk_overlap` 对检索质量的影响&quot;, &quot;掌握如何将向量检索封装成 Tool，让 Agent 按需触发 RAG 检索&quot;]" challenge="替换示例中的文档为你自己的 Markdown 笔记，调整 `k=2` 与 `k=5` 对比回答的准确度与 Token 消耗差异。" />
