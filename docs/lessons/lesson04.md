---
title: "Lesson 04: 提示词与中间件"
description: "掌握提示词设计和中间件系统"
outline: [2, 3]
---

# Lesson 04：提示词与中间件

<LessonHeader slug="lesson04" stage="第一阶段：基础入门" module-code="1.4" difficulty="入门" duration="约 35 分钟" :demo-count="6" source-file="lesson04_prompts_and_middleware.py" prerequisite="L03 工具高级用法" prerequisite-link="/lessons/lesson03" :apis="[&quot;ChatPromptTemplate&quot;, &quot;dynamic_prompt&quot;, &quot;before_model&quot;, &quot;after_model&quot;, &quot;wrap_tool_call&quot;]" />

## 核心概念导读

当系统越来越复杂，硬编码一段 System Prompt 很快会失控。本课介绍动态提示词模板与 LangChain 中间件（Middleware）机制，让你能够在模型调用前后、工具执行前后插入统一逻辑（如权限校验、敏感词过滤、日志审计、动态切换人设或模型）。

::: tip 本课学习目标与知识点
**学习目标**：掌握提示词设计和中间件系统

**核心知识点**：
- 静态提示词模板
- 动态提示词（@dynamic_prompt）
- AgentState 和 Runtime（中间件的基础参数）
- 中间件 7 种 hook
- wrap_model_call 和 wrap_tool_call
:::

## 架构与执行脉络

```text
输入请求 ─▶ [before_model 钩子] ─▶ LLM 调用 ─▶ [after_model 钩子]
                                       │
                                 [wrap_tool_call 拦截]
                                       ▼
                                   工具执行与审计
```

## 本课 Demo 列表

> 原始完整文件 `lesson04_prompts_and_middleware.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：静态提示词设计最佳实践** | 掌握高质量的静态提示词设计 | `python demos/lesson04/example_1.py` |
| 2 | **示例 2：动态提示词 - 根据上下文生成提示** | 使用 @dynamic_prompt 装饰器创建动态提示词 | `python demos/lesson04/example_2.py` |
| 3 | **示例 3：AgentState 和 Runtime 详解** | 理解中间件的两个核心参数 | `python demos/lesson04/example_3.py` |
| 4 | **示例 4：中间件 - 7 种 hook 完整生命周期** | 掌握 LangChain 中间件的所有 hook 类型 | `python demos/lesson04/example_4.py` |
| 5 | **示例 5：wrap_model_call - 模型调用包装** | 掌握 wrap_model_call 中间件 | `python demos/lesson04/example_5.py` |
| 6 | **示例 6：综合实战 - 智能客服系统** | 综合运用提示词和中间件 | `python demos/lesson04/example_6.py` |

## 示例 1：静态提示词设计最佳实践

::: info 示例说明
**目标**：掌握高质量的静态提示词设计

**要点**：
- 角色定义
- 行为准则
- 工具使用指南
:::

**单独运行此示例**（共 93 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson04/example_1.py
```

<<< @/../demos/lesson04/example_1.py

## 示例 2：动态提示词 - 根据上下文生成提示

::: info 示例说明
**目标**：使用 @dynamic_prompt 装饰器创建动态提示词

**要点**：
- @dynamic_prompt 装饰器
- 根据运行时上下文生成提示
:::

**单独运行此示例**（共 129 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson04/example_2.py
```

<<< @/../demos/lesson04/example_2.py

## 示例 3：AgentState 和 Runtime 详解

::: info 示例说明
**目标**：理解中间件的两个核心参数

**要点**：
- AgentState 是什么（3 个内置字段）
- Runtime 是什么（context、model 属性）
- 如何在中间件中读写它们
- AgentState / Runtime / ToolRuntime 对比
:::

**单独运行此示例**（共 232 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson04/example_3.py
```

<<< @/../demos/lesson04/example_3.py

## 示例 4：中间件 - 7 种 hook 完整生命周期

::: info 示例说明
**目标**：掌握 LangChain 中间件的所有 hook 类型

**要点**：
- 7 种装饰器的执行时机和返回值
- wrap_model_call 的责任链模式
- wrap_tool_call 的工具包装
:::

**单独运行此示例**（共 158 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson04/example_4.py
```

<<< @/../demos/lesson04/example_4.py

## 示例 5：wrap_model_call - 模型调用包装

::: info 示例说明
**目标**：掌握 wrap_model_call 中间件

**要点**：
- 拦截模型调用
- 实现重试逻辑
- 动态模型选择
:::

**单独运行此示例**（共 124 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson04/example_5.py
```

<<< @/../demos/lesson04/example_5.py

## 示例 6：综合实战 - 智能客服系统

::: info 示例说明
**目标**：综合运用提示词和中间件

**要点**：
- @dynamic_prompt 动态提示词
- @wrap_tool_call 工具监控
- @before_model 消息限流
- 完整的实战项目
:::

**单独运行此示例**（共 178 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson04/example_6.py
```

<<< @/../demos/lesson04/example_6.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 多个 Middleware 同时挂载时，执行顺序与注册顺序强相关：前置钩子正序执行，后置钩子通常逆序包回。
- 动态提示词里尽量避免塞入过长且无结构的原始数据，否则会迅速挤占上下文窗口并稀释核心指令权重。
:::

<LessonChecklist slug="lesson04" :items="[&quot;能根据用户角色或运行时状态动态生成 System Prompt&quot;, &quot;理解 Middleware 的洋葱模型与 `before_model` / `after_model` 的触发时机&quot;, &quot;知道如何用中间件做统一的日志记录、限流或内容合规审查&quot;]" challenge="编写一个自定义 Middleware：在每次调用模型前打印当前消息条数，并在模型返回后统计耗时（毫秒）。" />
