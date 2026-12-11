---
title: "Lesson 02: 模型与消息"
description: "深入掌握模型配置、消息类型、结构化输出和流式输出"
outline: [2, 3]
---

# Lesson 02：模型与消息

<LessonHeader slug="lesson02" stage="第一阶段：基础入门" module-code="1.2" difficulty="入门" duration="约 30 分钟" :demo-count="5" source-file="lesson02_models_and_messages.py" prerequisite="L01 环境搭建与快速入门" prerequisite-link="/lessons/lesson01" :apis="[&quot;init_chat_model&quot;, &quot;with_structured_output&quot;, &quot;bind_tools&quot;, &quot;BaseModel&quot;, &quot;stream&quot;]" />

## 核心概念导读

在真实工程中，大模型不仅要“会聊天”，更要能稳定输出 JSON 结构给下游代码消费。本课深入拆解 Chat Model 的底层消息协议、流式输出（Streaming）、基于 Pydantic 的结构化输出，以及模型原生 Tool Calling 机制。

::: tip 本课学习目标与知识点
**学习目标**：深入掌握模型配置、消息类型、结构化输出和流式输出

**核心知识点**：
- 模型参数配置（temperature、max_tokens 等）
- 消息类型详解（SystemMessage、HumanMessage、AIMessage）
- 结构化输出（Structured Output）
- 流式输出（Streaming）
- 工具调用基础（Tool Calling）
:::

## 架构与执行脉络

```text
[SystemMessage, HumanMessage, ...]
               │
               ▼
     ChatModel.invoke / stream
      ├── 普通文本 ──▶ AIMessage.content
      ├── with_structured_output(Schema) ──▶ Pydantic 对象
      └── bind_tools([fn]) ──▶ AIMessage.tool_calls
```

## 本课 Demo 列表

> 原始完整文件 `lesson02_models_and_messages.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：模型参数配置详解** | 掌握模型的各种配置参数 | `python demos/lesson02/example_1.py` |
| 2 | **示例 2：消息类型与多轮对话** | 深入理解不同类型的消息及其用法 | `python demos/lesson02/example_2.py` |
| 3 | **示例 3：结构化输出（Structured Output）** | 让 AI 按照指定格式返回数据 | `python demos/lesson02/example_3.py` |
| 4 | **示例 4：流式输出（Streaming）** | 实现实时输出，提升用户体验 | `python demos/lesson02/example_4.py` |
| 5 | **示例 5：综合实战 - 智能数据分析助手** | 综合运用所有知识，创建生产级 Agent | `python demos/lesson02/example_5.py` |

## 示例 1：模型参数配置详解

::: info 示例说明
**目标**：掌握模型的各种配置参数

**要点**：
- temperature：控制输出随机性
- max_tokens：限制输出长度
- timeout：超时设置
- 不同参数对输出的影响
:::

**单独运行此示例**（共 88 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_1.py
```

<<< @/../demos/lesson02/example_1.py

## 示例 2：消息类型与多轮对话

::: info 示例说明
**目标**：深入理解不同类型的消息及其用法

**要点**：
- SystemMessage：系统指令
- HumanMessage：用户消息
- AIMessage：AI 回复（可手动构建）
- 多轮对话历史管理
:::

**单独运行此示例**（共 80 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_2.py
```

<<< @/../demos/lesson02/example_2.py

## 示例 3：结构化输出（Structured Output）

::: info 示例说明
**目标**：让 AI 按照指定格式返回数据

**要点**：
- 使用 dataclass 定义输出格式
- response_format 参数
- 结构化数据的应用场景
:::

**单独运行此示例**（共 123 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_3.py
```

<<< @/../demos/lesson02/example_3.py

## 示例 4：流式输出（Streaming）

::: info 示例说明
**目标**：实现实时输出，提升用户体验

**要点**：
- stream() 方法
- 实时显示生成内容
- 流式输出的应用场景
:::

**单独运行此示例**（共 125 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_4.py
```

<<< @/../demos/lesson02/example_4.py

## 示例 5：综合实战 - 智能数据分析助手

::: info 示例说明
**目标**：综合运用所有知识，创建生产级 Agent

**要点**：
- 模型参数配置
- 多工具协作
- 结构化输出
- 流式输出
- 完整的实战项目
:::

**单独运行此示例**（共 164 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_5.py
```

<<< @/../demos/lesson02/example_5.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 使用 `with_structured_output` 时，务必给 Pydantic 字段写明 `Field(description=...)`，否则模型容易填错字段语义或格式。
- `bind_tools` 只是把工具声明发给模型，模型返回的 `tool_calls` 只是“调用意图”，并不会自动执行函数（自动执行循环由 Agent 负责）。
- 不同模型厂商对 `temperature`、流式 tool_calls 的支持略有差异，切换模型时建议先跑一遍最小 Demo 验证。
:::

<LessonChecklist slug="lesson02" :items="[&quot;能够用 Pydantic `BaseModel` 约束模型输出严格的业务数据结构&quot;, &quot;理解 `bind_tools` 与 `create_agent` 的区别：一个是单次决策，一个是循环执行&quot;, &quot;掌握 `stream()` 流式输出并能实时打印 token 片段&quot;]" challenge="改造结构化输出示例，定义一个 `BookReview(title, rating, pros, cons)` 模型，让 LLM 分析一段书评并返回强类型 Python 对象。" />
