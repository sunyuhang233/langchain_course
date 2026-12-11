---
title: "Lesson 22: 子代理系统"
description: "掌握 subagents 配置方法，实现上下文隔离和专业化代理"
outline: [2, 3]
---

# Lesson 22：子代理系统

<Badge type="tip" text="第六阶段：Deep Agents 框架" /> <Badge type="info" text="模块 6.2" /> <Badge type="info" text="共 4 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握 subagents 配置方法，实现上下文隔离和专业化代理

**核心知识点**：
- Subagents 配置详解（字典方式和 CompiledSubAgent）
- 通用子代理（general-purpose subagent）
:::

> 原始完整文件：`lesson22_deepagents_subagents.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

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
