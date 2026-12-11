---
title: "Lesson 05: Agent 基础"
description: "掌握 Agent 架构和 create_agent API"
outline: [2, 3]
---

# Lesson 05：Agent 基础

<Badge type="tip" text="第二阶段：LangChain 核心应用" /> <Badge type="info" text="模块 2.1" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握 Agent 架构和 create_agent API

**核心知识点**：
- Agent 概念与架构
- create_agent 详细用法
- ReAct Agent 模式
- Agent 状态管理
- 工具调用（Tool Calls）机制详解
:::

> 原始完整文件：`lesson05_agent_basics.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：Agent 架构深度解析** | 理解 Agent 的内部工作原理 | `python demos/lesson05/example_1.py` |
| 2 | **示例 2：create_agent 参数详解** | 掌握 create_agent 的所有关键参数 | `python demos/lesson05/example_2.py` |
| 3 | **示例 3：ReAct 模式深度理解** | 深入理解 Reasoning + Acting 模式 | `python demos/lesson05/example_3.py` |
| 4 | **示例 4：Agent 状态管理** | 掌握 Agent 状态的读取和修改 | `python demos/lesson05/example_4.py` |
| 5 | **示例 5：综合实战 - 研究助手 Agent** | 创建完整的研究助手 Agent | `python demos/lesson05/example_5.py` |

## 示例 1：Agent 架构深度解析

::: info 示例说明
**目标**：理解 Agent 的内部工作原理

**要点**：
- Agent 的执行流程
- ReAct 模式详解
- 消息流转过程
:::

**单独运行此示例**（共 100 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_1.py
```

<<< @/../demos/lesson05/example_1.py

## 示例 2：create_agent 参数详解

::: info 示例说明
**目标**：掌握 create_agent 的所有关键参数

**要点**：
- model：模型配置
- tools：工具列表
- system_prompt：系统提示
- middleware：中间件
- name：Agent 名称
:::

**单独运行此示例**（共 84 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_2.py
```

<<< @/../demos/lesson05/example_2.py

## 示例 3：ReAct 模式深度理解

::: info 示例说明
**目标**：深入理解 Reasoning + Acting 模式

**要点**：
- Reasoning：推理步骤
- Acting：行动（工具调用）
- Observation：观察结果
- 循环直到完成
:::

**单独运行此示例**（共 186 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_3.py
```

<<< @/../demos/lesson05/example_3.py

## 示例 4：Agent 状态管理

::: info 示例说明
**目标**：掌握 Agent 状态的读取和修改

**要点**：
- 访问 Agent 内部状态
- 自定义状态字段
- 状态持久化基础
:::

**单独运行此示例**（共 116 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_4.py
```

<<< @/../demos/lesson05/example_4.py

## 示例 5：综合实战 - 研究助手 Agent

::: info 示例说明
**目标**：创建完整的研究助手 Agent

**要点**：
- 多工具协作
- 状态管理
- 错误处理
- 完整的 ReAct 流程
:::

**单独运行此示例**（共 128 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson05/example_5.py
```

<<< @/../demos/lesson05/example_5.py
