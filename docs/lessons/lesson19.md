---
title: "Lesson 19: 自定义工作流"
description: "掌握复杂业务流程的设计与实现"
outline: [2, 3]
---

# Lesson 19：自定义工作流

<LessonHeader slug="lesson19" stage="第五阶段：多代理系统" module-code="5.5" difficulty="架构" duration="约 40 分钟" :demo-count="6" source-file="lesson19_multi_agent_workflow.py" prerequisite="L18 多代理工具系统" prerequisite-link="/lessons/lesson18" :apis="[&quot;Hybrid Workflow&quot;, &quot;Deterministic + Agentic&quot;, &quot;StateGraph&quot;, &quot;Approval Gate&quot;]" />

## 核心概念导读

真实企业系统极少是“纯自由发挥的 Agent”，也极少是“纯写死的脚本”，而是**确定性工作流 + 局部智能代理**的混合体。本课教你如何把固定业务规则（审批、校验、格式转换）用代码锁死，只在需要推理和泛化的节点嵌入 Agent。

::: tip 本课学习目标与知识点
**学习目标**：掌握复杂业务流程的设计与实现

**核心知识点**：
- 代理与自定义流程混合
- 复杂业务逻辑实现
- 条件工作流
- 并行任务处理
- 综合实战：数据分析流水线
:::

## 架构与执行脉络

```text
[固定规则预处理] ─▶ [智能分析 Agent] ─▶ [确定性合规校验]
                                              ├── 通过 ─▶ [自动执行]
                                              └── 异常 ─▶ [人工兜底]
```

## 本课 Demo 列表

> 原始完整文件 `lesson19_multi_agent_workflow.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：代理与自定义流程混合** | 结合 Agent 自主决策与确定性流程 | `python demos/lesson19/example_1.py` |
| 2 | **示例 2：复杂业务逻辑实现** | 实现多步骤、多条件的复杂业务流程 | `python demos/lesson19/example_2.py` |
| 3 | **示例 3：条件工作流** | 基于不同条件动态调整工作流路径 | `python demos/lesson19/example_3.py` |
| 4 | **示例 4：并行任务处理** | 实现多个独立任务的并行执行与结果汇总 | `python demos/lesson19/example_4.py` |
| 5 | **示例 5：综合实战 - 数据分析流水线** | 构建完整的数据分析流水线工作流 | `python demos/lesson19/example_5.py` |
| 6 | **示例：使用 LangGraph StateGraph 显式构建工作流** | 掌握 LangGraph 的核心 API | `python demos/lesson19/example_6.py` |

## 示例 1：代理与自定义流程混合

::: info 示例说明
**目标**：结合 Agent 自主决策与确定性流程

**要点**：
- 何时使用 Agent，何时使用固定流程
- 混合架构的设计模式
- 流程编排与 Agent 调用的衔接
:::

**单独运行此示例**（共 124 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson19/example_1.py
```

<<< @/../demos/lesson19/example_1.py

## 示例 2：复杂业务逻辑实现

::: info 示例说明
**目标**：实现多步骤、多条件的复杂业务流程

**要点**：
- 状态机模式在工作流中的应用
- 多阶段处理管道
- 异常处理与回滚机制
:::

**单独运行此示例**（共 145 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson19/example_2.py
```

<<< @/../demos/lesson19/example_2.py

## 示例 3：条件工作流

::: info 示例说明
**目标**：基于不同条件动态调整工作流路径

**要点**：
- 条件分支设计
- 动态工具选择
- 路由模式
:::

**单独运行此示例**（共 96 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson19/example_3.py
```

<<< @/../demos/lesson19/example_3.py

## 示例 4：并行任务处理

::: info 示例说明
**目标**：实现多个独立任务的并行执行与结果汇总

**要点**：
- 任务分解与并行调度
- 结果聚合模式
- 并发控制
:::

**单独运行此示例**（共 123 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson19/example_4.py
```

<<< @/../demos/lesson19/example_4.py

## 示例 5：综合实战 - 数据分析流水线

::: info 示例说明
**目标**：构建完整的数据分析流水线工作流

**要点**：
- 多阶段数据处理管道
- 数据传递与上下文管理
- 质量控制与异常处理
- 完整的生产级实现
:::

**单独运行此示例**（共 214 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson19/example_5.py
```

<<< @/../demos/lesson19/example_5.py

## 示例：使用 LangGraph StateGraph 显式构建工作流

::: info 示例说明
**目标**：掌握 LangGraph 的核心 API

**要点**：
- StateGraph 的定义与使用
- START、END、条件边
- 节点函数与状态传递
- 条件路由
:::

**单独运行此示例**（共 340 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson19/example_6.py
```

<<< @/../demos/lesson19/example_6.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 工程黄金法则：能用确定性 Python 代码 100% 保证的逻辑（金额计算、权限判断、格式校验），绝不交给 LLM 碰运气。
- 为混合工作流的每个关键边界定义清晰的输入输出契约（TypedDict / Pydantic），便于单元测试。
:::

<LessonChecklist slug="lesson19" :items="[&quot;能判断业务流程中哪些环节适合用确定性代码，哪些环节适合用 Agent&quot;, &quot;掌握在 LangGraph 中混合编排普通函数节点与 Agent 节点&quot;, &quot;理解如何通过确定性校验网关为 AI 输出兜底&quot;]" challenge="设计一个“内容发布混合流”：Agent 负责生成文案 -&gt; 确定性函数检查字数与违禁词 -&gt; 不通过则打回重写，通过则输出发布 JSON。" />
