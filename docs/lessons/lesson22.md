---
title: "Lesson 22: 子代理系统"
description: "掌握 subagents 配置方法，实现上下文隔离和专业化代理"
outline: [2, 3]
---

# Lesson 22：子代理系统

<LessonHeader slug="lesson22" stage="第六阶段：Deep Agents 框架" module-code="6.2" difficulty="架构" duration="约 35 分钟" :demo-count="4" source-file="lesson22_deepagents_subagents.py" prerequisite="L21 Backend 存储后端" prerequisite-link="/lessons/lesson21" :apis="[&quot;subagents&quot;, &quot;task tool&quot;, &quot;Context Isolation&quot;, &quot;create_deep_agent&quot;]" />

## 核心概念导读

长任务最怕上下文爆炸。Deep Agents 通过 **Subagents 子代理系统**，让主代理把“深度搜索”“代码审查”“数据清洗”等重活委托给拥有独立上下文窗口的子代理执行，子代理干完活只把精炼结论汇报回来，主上下文始终清爽。

::: tip 本课学习目标与知识点
**学习目标**：掌握 subagents 配置方法，实现上下文隔离和专业化代理

**核心知识点**：
- Subagents 配置详解（字典方式和 CompiledSubAgent）
- 通用子代理（general-purpose subagent）
:::

## 架构与执行脉络

```text
主 Deep Agent (保持干净的全局规划上下文)
      │ 调用 task(subagent='researcher', prompt=...)
      ▼
子代理独立上下文（疯狂搜索/读 20 篇资料/试错）
      │ 只返回 300 字精炼摘要
      ▼
主 Deep Agent 汇总决策
```

## 本课 Demo 列表

> 原始完整文件 `lesson22_deepagents_subagents.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：Subagents 基础配置** | 理解 Subagents 的配置方法和核心概念 | `python demos/lesson22/example_1.py` |
| 2 | **示例 2：多个专业化子代理** | 掌握多子代理协作模式 | `python demos/lesson22/example_2.py` |
| 3 | **示例 3：通用子代理** | 理解通用子代理的作用和配置 | `python demos/lesson22/example_3.py` |
| 4 | **示例 4：CompiledSubAgent - 复杂子代理** | 掌握使用预编译 LangGraph 图作为子代理 | `python demos/lesson22/example_4.py` |

## 示例 1：Subagents 基础配置

::: info 示例说明
**目标**：理解 Subagents 的配置方法和核心概念

**要点**：
- SubAgent 字典格式配置
- 子代理的字段说明
- 主代理如何调用子代理
:::

**单独运行此示例**（共 187 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson22/example_1.py
```

<<< @/../demos/lesson22/example_1.py

## 示例 2：多个专业化子代理

::: info 示例说明
**目标**：掌握多子代理协作模式

**要点**：
- 配置多个专业化子代理
- 不同子代理使用不同工具和模型
- 主代理协调多子代理工作流
:::

**单独运行此示例**（共 157 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson22/example_2.py
```

<<< @/../demos/lesson22/example_2.py

## 示例 3：通用子代理

::: info 示例说明
**目标**：理解通用子代理的作用和配置

**要点**：
- 通用子代理的自动继承特性
- 覆盖默认通用子代理
- 上下文隔离 without 特殊行为
:::

**单独运行此示例**（共 132 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson22/example_3.py
```

<<< @/../demos/lesson22/example_3.py

## 示例 4：CompiledSubAgent - 复杂子代理

::: info 示例说明
**目标**：掌握使用预编译 LangGraph 图作为子代理

**要点**：
- CompiledSubAgent 的使用场景
- 创建自定义 LangGraph 图
- 封装为子代理
:::

**单独运行此示例**（共 110 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson22/example_4.py
```

<<< @/../demos/lesson22/example_4.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 给子代理分配任务时，Prompt 必须交代清楚“输入背景 + 期望输出格式”，因为子代理默认看不到主代理的完整聊天历史。
- 子代理可以配置不同模型（如主代理用强推理模型，子代理用快速低价模型），大幅优化成本与速度。
:::

<LessonChecklist slug="lesson22" :items="[&quot;理解 Deep Agents 中“预定义 subagents”与“通用临时 task 委托”的区别&quot;, &quot;明白子代理机制如何实现上下文隔离（Context Isolation）&quot;, &quot;掌握为主代理和子代理分配不同模型与专属工具集的配置方法&quot;]" challenge="定义两个子代理：`code_writer` 和 `code_reviewer`，让主代理先委托写一段工具代码，再把结果交给 reviewer 审查并输出最终版。" />
