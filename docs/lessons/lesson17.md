---
title: "Lesson 17: 路由器 (Router)"
description: "掌握路由器模式与动态路由决策"
outline: [2, 3]
---

# Lesson 17：路由器 (Router)

<LessonHeader slug="lesson17" stage="第五阶段：多代理系统" module-code="5.3" difficulty="架构" duration="约 35 分钟" :demo-count="6" source-file="lesson17_multi_agent_router.py" prerequisite="L15 多代理基础" prerequisite-link="/lessons/lesson15" :apis="[&quot;Router&quot;, &quot;Send&quot;, &quot;Parallel Fan-out&quot;, &quot;Structured Routing&quot;]" />

## 核心概念导读

面对多源知识库（如 GitHub 文档、Notion、内部 Wiki），全部塞进一次检索既慢又不准。本课学习 **Router（路由器）** 模式：用轻量分类器或结构化输出先判别意图，再精准分发给一个或多个垂直专家并行处理并汇总。

::: tip 本课学习目标与知识点
**学习目标**：掌握路由器模式与动态路由决策

**核心知识点**：
- 基础路由器设计与实现
- 多源知识库路由
- 动态路由决策机制
- 路由策略优化
- 智能咨询系统实战
:::

## 架构与执行脉络

```text
                 ┌─▶ [代码库专家] ─┐
用户问题 ─▶ [Router] ─▶ [文档专家]   ─┼─▶ [汇总合成] ─▶ 最终答案
                 └─▶ [工单专家]   ─┘
```

## 本课 Demo 列表

> 原始完整文件 `lesson17_multi_agent_router.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：基础路由器（按问题类型路由）** | 实现按问题类型路由到不同代理 | `python demos/lesson17/example_1.py` |
| 2 | **示例 2：多源知识库路由** | 根据问题来源路由到不同知识库 | `python demos/lesson17/example_2.py` |
| 3 | **示例 3：动态路由决策** | 基于多种因素动态决定路由策略 | `python demos/lesson17/example_3.py` |
| 4 | **示例 4：路由策略优化** | 优化路由效率和准确率 | `python demos/lesson17/example_4.py` |
| 5 | **示例 5：综合实战 - 智能咨询系统** | 构建完整的智能咨询路由系统 | `python demos/lesson17/example_5.py` |
| 6 | **补充示例：使用 LangGraph Send API 实现并行路由** | 掌握并行路由的实现方式 | `python demos/lesson17/example_6.py` |

## 示例 1：基础路由器（按问题类型路由）

::: info 示例说明
**目标**：实现按问题类型路由到不同代理

**要点**：
- 路由器代理的设计模式
- 意图识别与分类
- 目标代理选择逻辑
:::

**单独运行此示例**（共 156 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson17/example_1.py
```

<<< @/../demos/lesson17/example_1.py

## 示例 2：多源知识库路由

::: info 示例说明
**目标**：根据问题来源路由到不同知识库

**要点**：
- 多知识库架构
- 知识源识别
- 跨库检索策略
:::

**单独运行此示例**（共 134 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson17/example_2.py
```

<<< @/../demos/lesson17/example_2.py

## 示例 3：动态路由决策

::: info 示例说明
**目标**：基于多种因素动态决定路由策略

**要点**：
- 多维度评估（紧急度、复杂度、权限）
- 路由权重计算
- 动态策略调整
:::

**单独运行此示例**（共 177 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson17/example_3.py
```

<<< @/../demos/lesson17/example_3.py

## 示例 4：路由策略优化

::: info 示例说明
**目标**：优化路由效率和准确率

**要点**：
- 路由缓存机制
- 置信度评估
- 回退策略
:::

**单独运行此示例**（共 180 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson17/example_4.py
```

<<< @/../demos/lesson17/example_4.py

## 示例 5：综合实战 - 智能咨询系统

::: info 示例说明
**目标**：构建完整的智能咨询路由系统

**要点**：
- 多层级路由架构
- 动态策略选择
- 完整业务流程
:::

**单独运行此示例**（共 172 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson17/example_5.py
```

<<< @/../demos/lesson17/example_5.py

## 补充示例：使用 LangGraph Send API 实现并行路由

::: info 示例说明
**目标**：掌握并行路由的实现方式

**要点**：
- Send API 的用法
- 并行执行 vs 串行执行
- 多领域同时查询
:::

**单独运行此示例**（共 175 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson17/example_6.py
```

<<< @/../demos/lesson17/example_6.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 路由节点本身应优先使用低延迟、低成本的小模型 + 结构化输出，避免把路由做成性能瓶颈。
- 复合问题可能同时命中多个领域，设计路由时要支持“多路并行派发（Fan-out）”而不仅是单选。
:::

<LessonChecklist slug="lesson17" :items="[&quot;掌握基于结构化输出实现高可靠性的意图路由器&quot;, &quot;理解单路路由与多路并行派发（Map-Reduce / Send）的区别&quot;, &quot;知道如何把多个垂直专家的局部结果融合成一致的最终回复&quot;]" challenge="给路由器增加一个 `fallback` 默认分支，当用户输入完全不属于任何专业领域时，直接由通用问答节点快速响应。" />
