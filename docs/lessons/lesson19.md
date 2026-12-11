---
title: "Lesson 19: 自定义工作流"
description: "掌握复杂业务流程的设计与实现"
outline: [2, 3]
---

# Lesson 19：自定义工作流

<Badge type="tip" text="第五阶段：多代理系统" /> <Badge type="info" text="模块 5.5" /> <Badge type="info" text="共 6 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握复杂业务流程的设计与实现

**核心知识点**：
- 代理与自定义流程混合
- 复杂业务逻辑实现
- 条件工作流
- 并行任务处理
- 综合实战：数据分析流水线
:::

> 原始完整文件：`lesson19_multi_agent_workflow.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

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
