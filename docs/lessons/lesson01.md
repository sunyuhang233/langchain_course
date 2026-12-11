---
title: "Lesson 01: 环境搭建与快速入门"
description: "创建第一个 LangChain Agent，掌握核心概念"
outline: [2, 3]
---

# Lesson 01：环境搭建与快速入门

<Badge type="tip" text="第一阶段：基础入门" /> <Badge type="info" text="模块 1.1" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：创建第一个 LangChain Agent，掌握核心概念

**核心知识点**：
- 环境配置与初始化
- 模型初始化（init_chat_model）
- Agent 创建与调用
- 工具定义与使用
- Langfuse 回调追踪
:::

> 原始完整文件：`lesson01_environment_and_quickstart.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：最简单的 Agent - Hello World** | 创建一个能回答简单问题的 Agent | `python demos/lesson01/example_1.py` |
| 2 | **示例 2：带工具的 Agent - 天气查询** | 创建能调用工具的 Agent | `python demos/lesson01/example_2.py` |
| 3 | **示例 3：多工具协作 Agent** | 掌握多工具 Agent 的创建和使用 | `python demos/lesson01/example_3.py` |
| 4 | **示例 4：消息类型与对话历史** | 理解不同类型的消息及其用法 | `python demos/lesson01/example_4.py` |
| 5 | **示例 5：完整实战项目 - 智能助手** | 综合运用所有知识，创建生产级 Agent | `python demos/lesson01/example_5.py` |

## 示例 1：最简单的 Agent - Hello World

::: info 示例说明
**目标**：创建一个能回答简单问题的 Agent

**要点**：
- 初始化大模型
- 创建基础 Agent
- 调用 Agent 并获取结果
:::

**单独运行此示例**（共 153 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_1.py
```

<<< @/../demos/lesson01/example_1.py

## 示例 2：带工具的 Agent - 天气查询

::: info 示例说明
**目标**：创建能调用工具的 Agent

**要点**：
- 使用 @tool 装饰器定义工具
- 工具列表传递给 Agent
- Agent 自动选择合适的工具
:::

**单独运行此示例**（共 99 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_2.py
```

<<< @/../demos/lesson01/example_2.py

## 示例 3：多工具协作 Agent

::: info 示例说明
**目标**：掌握多工具 Agent 的创建和使用

**要点**：
- 定义多个工具
- Agent 自动选择合适工具
- 工具组合使用
:::

**单独运行此示例**（共 91 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_3.py
```

<<< @/../demos/lesson01/example_3.py

## 示例 4：消息类型与对话历史

::: info 示例说明
**目标**：理解不同类型的消息及其用法

**要点**：
- SystemMessage、HumanMessage、AIMessage
- 构建对话历史
- 多轮对话
:::

**单独运行此示例**（共 88 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_4.py
```

<<< @/../demos/lesson01/example_4.py

## 示例 5：完整实战项目 - 智能助手

::: info 示例说明
**目标**：综合运用所有知识，创建生产级 Agent

**要点**：
- 完整的工具定义流程
- 模型参数配置
- 系统提示词设计
- 回调追踪
:::

**单独运行此示例**（共 125 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson01/example_5.py
```

<<< @/../demos/lesson01/example_5.py
