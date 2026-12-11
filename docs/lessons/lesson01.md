---
title: "Lesson 01: 环境搭建与快速入门"
description: "创建第一个 LangChain Agent，掌握核心概念"
outline: [2, 3]
---

# Lesson 01：环境搭建与快速入门

<LessonHeader slug="lesson01" stage="第一阶段：基础入门" module-code="1.1" difficulty="入门" duration="约 25 分钟" :demo-count="5" source-file="lesson01_environment_and_quickstart.py" prerequisite="环境配置与 .env 准备" prerequisite-link="/guide/getting-started" :apis="[&quot;init_chat_model&quot;, &quot;create_agent&quot;, &quot;@tool&quot;, &quot;HumanMessage&quot;, &quot;CallbackHandler&quot;]" />

## 核心概念导读

本课是你进入 LangChain 生态的第一步。与其直接背概念，我们用 5 个递进式 Demo 带你从零跑通一个最小可用 Agent：先让大模型直接回答问题，再给它接上外部工具（查天气、计算器），最后理解消息列表如何构成多轮上下文，并接入 Langfuse 看到每一次模型调用的完整链路。

::: tip 本课学习目标与知识点
**学习目标**：创建第一个 LangChain Agent，掌握核心概念

**核心知识点**：
- 环境配置与初始化
- 模型初始化（init_chat_model）
- Agent 创建与调用
- 工具定义与使用
- Langfuse 回调追踪
:::

## 架构与执行脉络

```text
用户输入 (HumanMessage)
      │
      ▼
┌──────────────┐   需要外部信息？   ┌───────────────────┐
│  LLM 大模型   │ ───────────────▶ │ @tool 工具函数执行 │
│ (决策与推理)  │ ◀─────────────── │ (返回 ToolMessage) │
└──────────────┘   拿到工具结果后   └───────────────────┘
      │ 信息充足
      ▼
最终回答 (AIMessage)
```

## 本课 Demo 列表

> 原始完整文件 `lesson01_environment_and_quickstart.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：最简单的 Agent - Hello World** | 创建一个能回答简单问题的 Agent | `python demos/lesson01/example_1.py` |
| 2 | **示例 2：带工具的 Agent - 天气查询** | 创建能调用工具的 Agent | `python demos/lesson01/example_2.py` |
| 3 | **示例 3：多工具协作 Agent** | 掌握多工具 Agent 的创建和使用 | `python demos/lesson01/example_3.py` |
| 4 | **示例 4：消息类型与对话历史** | 理解不同类型的消息及其用法 | `python demos/lesson01/example_4.py` |
| 5 | **示例 5：完整实战项目 - 智能助手** | 综合运用所有知识，创建生产级 Agent | `python demos/lesson01/example_5.py` |

## 示例 1：最简单的 Agent - Hello World

::: info 示例说明
**目标**：创建一个能回答简单问题的 Agent

**要点**：
- 初始化大模型
- 创建基础 Agent
- 调用 Agent 并获取结果
:::

**单独运行此示例**（共 153 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_1.py
```

<<< @/../demos/lesson01/example_1.py

## 示例 2：带工具的 Agent - 天气查询

::: info 示例说明
**目标**：创建能调用工具的 Agent

**要点**：
- 使用 @tool 装饰器定义工具
- 工具列表传递给 Agent
- Agent 自动选择合适的工具
:::

**单独运行此示例**（共 99 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_2.py
```

<<< @/../demos/lesson01/example_2.py

## 示例 3：多工具协作 Agent

::: info 示例说明
**目标**：掌握多工具 Agent 的创建和使用

**要点**：
- 定义多个工具
- Agent 自动选择合适工具
- 工具组合使用
:::

**单独运行此示例**（共 91 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_3.py
```

<<< @/../demos/lesson01/example_3.py

## 示例 4：消息类型与对话历史

::: info 示例说明
**目标**：理解不同类型的消息及其用法

**要点**：
- SystemMessage、HumanMessage、AIMessage
- 构建对话历史
- 多轮对话
:::

**单独运行此示例**（共 88 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_4.py
```

<<< @/../demos/lesson01/example_4.py

## 示例 5：完整实战项目 - 智能助手

::: info 示例说明
**目标**：综合运用所有知识，创建生产级 Agent

**要点**：
- 完整的工具定义流程
- 模型参数配置
- 系统提示词设计
- 回调追踪
:::

**单独运行此示例**（共 125 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_5.py
```

<<< @/../demos/lesson01/example_5.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 运行报错 `AuthenticationError` 或连接超时：请先确认仓库根目录已创建 `.env` 文件，且 `OPENAI_API_KEY` 与 `OPENAI_API_BASE` 已正确填写。
- Agent 没有调用你写的工具：大模型完全依赖 `@tool` 函数的 **docstring 描述和参数类型注解** 来判断是否调用，描述越清晰，命中率越高。
- 没配置 Langfuse 也能跑吗？可以。Langfuse 属于可选可观测性回调，不配置环境变量不会影响核心 Agent 运行。
:::

<LessonChecklist slug="lesson01" :items="[&quot;已成功在本地运行 `demos/lesson01/example_1.py` 并看到 Agent 正常输出&quot;, &quot;理解 `init_chat_model` 与 `create_agent` 各自负责的职责&quot;, &quot;明白为什么定义 `@tool` 时必须写清楚函数文档字符串和参数类型&quot;, &quot;能够区分 `SystemMessage`、`HumanMessage` 和 `AIMessage` 的作用&quot;]" challenge="在 `demos/lesson01/example_3.py` 中新增一个 `get_current_time` 工具，让 Agent 回答“现在几点了？顺便帮我算一下 23 * 47”，观察它是否自动连续调用两个工具。" />
