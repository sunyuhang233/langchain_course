---
title: "Lesson 18: 多代理工具系统"
description: "掌握技能系统的设计与实现"
outline: [2, 3]
---

# Lesson 18：多代理工具系统

<LessonHeader slug="lesson18" stage="第五阶段：多代理系统" module-code="5.4" difficulty="架构" duration="约 35 分钟" :demo-count="5" source-file="lesson18_multi_agent_tools.py" prerequisite="L17 路由器 (Router)" prerequisite-link="/lessons/lesson17" :apis="[&quot;Progressive Disclosure&quot;, &quot;Dynamic Tools&quot;, &quot;Skill Loading&quot;, &quot;On-demand Context&quot;]" />

## 核心概念导读

如果一个 Agent 拥有 50 个业务技能，一开始就把全部说明书塞进 System Prompt，不仅烧钱还会严重分散注意力。本课介绍**渐进式技能加载（Progressive Disclosure）**：平时只暴露轻量技能目录，按需动态加载详细 SOP 和专用工具。

::: tip 本课学习目标与知识点
**学习目标**：掌握技能系统的设计与实现

**核心知识点**：
- 基础技能定义与注册
- SQL 助理案例（技能按需加载）
- 渐进式技能加载
- 技能注册与管理机制
- 综合实战：全能助手
:::

## 架构与执行脉络

```text
初始状态：仅加载轻量技能索引（名称 + 一句话简介）
      │
      ▼  用户提出特定领域需求
按需调用 load_skill(name) ─▶ 注入该技能完整规范与专用上下文
```

## 本课 Demo 列表

> 原始完整文件 `lesson18_multi_agent_tools.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：基础技能定义** | 理解技能的基本概念和定义方式 | `python demos/lesson18/example_1.py` |
| 2 | **示例 2：SQL 助理案例（技能按需加载）** | 实现按需加载技能的 SQL 助理 | `python demos/lesson18/example_2.py` |
| 3 | **示例 3：渐进式技能加载** | 实现技能的渐进式加载与升级 | `python demos/lesson18/example_3.py` |
| 4 | **示例 4：技能注册与管理** | 实现技能的注册、查询、启用/禁用管理 | `python demos/lesson18/example_4.py` |
| 5 | **示例 5：综合实战 - 全能助手** | 构建带技能管理的全能助手 | `python demos/lesson18/example_5.py` |

## 示例 1：基础技能定义

::: info 示例说明
**目标**：理解技能的基本概念和定义方式

**要点**：
- 技能与工具的关系
- 技能的元数据（名称、描述、触发条件）
- 技能的注册与调用
:::

**单独运行此示例**（共 143 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson18/example_1.py
```

<<< @/../demos/lesson18/example_1.py

## 示例 2：SQL 助理案例（技能按需加载）

::: info 示例说明
**目标**：实现按需加载技能的 SQL 助理

**要点**：
- 技能按需加载策略
- 动态技能激活
- 上下文感知的技能选择
:::

**单独运行此示例**（共 163 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson18/example_2.py
```

<<< @/../demos/lesson18/example_2.py

## 示例 3：渐进式技能加载

::: info 示例说明
**目标**：实现技能的渐进式加载与升级

**要点**：
- 技能等级划分
- 渐进式激活流程
- 技能升级机制
:::

**单独运行此示例**（共 160 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson18/example_3.py
```

<<< @/../demos/lesson18/example_3.py

## 示例 4：技能注册与管理

::: info 示例说明
**目标**：实现技能的注册、查询、启用/禁用管理

**要点**：
- 技能注册中心
- 技能元数据管理
- 技能生命周期
:::

**单独运行此示例**（共 167 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson18/example_4.py
```

<<< @/../demos/lesson18/example_4.py

## 示例 5：综合实战 - 全能助手

::: info 示例说明
**目标**：构建带技能管理的全能助手

**要点**：
- 多类别技能管理
- 技能动态组合
- 完整业务流程
:::

**单独运行此示例**（共 148 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson18/example_5.py
```

<<< @/../demos/lesson18/example_5.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 技能目录的简介要做到“互斥且清晰”，否则模型在第一步就会选错要加载的技能。
- 动态加载进来的大段技能说明在任务结束后可考虑裁剪，避免污染后续无关对话。
:::

<LessonChecklist slug="lesson18" :items="[&quot;理解渐进式披露（Progressive Disclosure）如何解决上下文膨胀问题&quot;, &quot;掌握按需加载技能说明与工具上下文的实现套路&quot;, &quot;能在大型 SQL/运维助理场景中合理划分技能模块&quot;]" challenge="仿照示例新增一个 `data_cleaning` 技能，包含专属规范说明，验证 Agent 仅在提到“数据清洗”时才触发加载。" />
