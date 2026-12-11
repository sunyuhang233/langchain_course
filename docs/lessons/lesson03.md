---
title: "Lesson 03: 工具高级用法"
description: "掌握工具的高级定义技巧和运行时上下文访问"
outline: [2, 3]
---

# Lesson 03：工具高级用法

<LessonHeader slug="lesson03" stage="第一阶段：基础入门" module-code="1.3" difficulty="入门" duration="约 30 分钟" :demo-count="5" source-file="lesson03_tools_advanced.py" prerequisite="L02 模型与消息" prerequisite-link="/lessons/lesson02" :apis="[&quot;@tool&quot;, &quot;StructuredTool&quot;, &quot;args_schema&quot;, &quot;InjectedState&quot;, &quot;handle_tool_error&quot;]" />

## 核心概念导读

工具（Tool）是 Agent 触达外部世界的双手。本课超越最基础的 `@tool` 装饰器，重点解决工程落地中最常见的难题：复杂多参数校验、工具执行抛异常时如何优雅降级而不崩掉整个 Agent、以及如何将工具输出流式反馈给用户。

::: tip 本课学习目标与知识点
**学习目标**：掌握工具的高级定义技巧和运行时上下文访问

**核心知识点**：
- 工具定义的最佳实践
- 自定义工具名称和描述
- 高级参数 schema（Pydantic）
- 运行时上下文访问（ToolRuntime）
- 工具错误处理
:::

## 架构与执行脉络

```text
LLM 生成 tool_calls 参数
      │
      ▼
Pydantic args_schema 参数校验
      │
      ▼
执行工具函数 ──(异常)──▶ 返回可读错误提示给 LLM 自我修正
      │ (成功)
      ▼
返回 ToolMessage 驱动下一轮推理
```

## 本课 Demo 列表

> 原始完整文件 `lesson03_tools_advanced.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：工具定义的最佳实践** | 掌握工具定义的多种方式和最佳实践 | `python demos/lesson03/example_1.py` |
| 2 | **示例 2：高级参数 Schema（Pydantic）** | 使用 Pydantic 定义复杂的工具参数 | `python demos/lesson03/example_2.py` |
| 3 | **示例 3：运行时上下文访问（ToolRuntime）** | 掌握工具如何访问运行时信息 | `python demos/lesson03/example_3.py` |
| 4 | **示例 4：工具错误处理** | 掌握工具错误处理的最佳实践 | `python demos/lesson03/example_4.py` |
| 5 | **示例 5：综合实战 - 电商客服助手** | 综合运用所有工具知识，创建生产级客服 Agent | `python demos/lesson03/example_5.py` |

## 示例 1：工具定义的最佳实践

::: info 示例说明
**目标**：掌握工具定义的多种方式和最佳实践

**要点**：
- 基础工具定义（@tool 装饰器）
- 自定义工具名称
- 自定义工具描述
- 类型提示的重要性
:::

**单独运行此示例**（共 133 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_1.py
```

<<< @/../demos/lesson03/example_1.py

## 示例 2：高级参数 Schema（Pydantic）

::: info 示例说明
**目标**：使用 Pydantic 定义复杂的工具参数

**要点**：
- Pydantic BaseModel 定义参数
- Field 添加参数描述和默认值
- Literal 类型限制输入选项
:::

**单独运行此示例**（共 199 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_2.py
```

<<< @/../demos/lesson03/example_2.py

## 示例 3：运行时上下文访问（ToolRuntime）

::: info 示例说明
**目标**：掌握工具如何访问运行时信息

**要点**：
- ToolRuntime 的使用
- 访问对话历史（state）
- 访问用户上下文（context）
- 流式写入（stream_writer）
:::

**单独运行此示例**（共 341 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_3.py
```

<<< @/../demos/lesson03/example_3.py

## 示例 4：工具错误处理

::: info 示例说明
**目标**：掌握工具错误处理的最佳实践

**要点**：
- 工具内部异常处理
- 返回错误信息给 AI
- 使用 ToolMessage 处理错误
:::

**单独运行此示例**（共 137 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_4.py
```

<<< @/../demos/lesson03/example_4.py

## 示例 5：综合实战 - 电商客服助手

::: info 示例说明
**目标**：综合运用所有工具知识，创建生产级客服 Agent

**要点**：
- 复杂工具定义（Pydantic Schema）
- 运行时上下文访问
- 错误处理
- 多工具协作
:::

**单独运行此示例**（共 219 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_5.py
```

<<< @/../demos/lesson03/example_5.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 工具函数直接抛出未捕获异常会导致 Agent 中断；生产环境建议捕获业务异常并返回清晰的中文/英文错误说明，让模型有机会换参数重试。
- 不要把敏感凭据（如数据库密码、用户 Token）作为模型可填写的普通参数，应通过运行时上下文或注入机制传入。
:::

<LessonChecklist slug="lesson03" :items="[&quot;能使用 `args_schema` 为多参数工具编写严格的输入校验规则&quot;, &quot;理解工具错误处理机制，能让模型根据错误反馈自动重试&quot;, &quot;掌握同步工具与异步/流式工具的适用场景&quot;]" challenge="给一个自定义工具加上故意触发的除零/参数越界错误，对比“直接抛异常”与“返回友好错误提示”两种情况下 Agent 的最终表现。" />
