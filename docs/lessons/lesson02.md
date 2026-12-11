---
title: "Lesson 02: 模型与消息"
description: "深入掌握模型配置、消息类型、结构化输出和流式输出"
outline: [2, 3]
---

# Lesson 02：模型与消息

<Badge type="tip" text="第一阶段：基础入门" /> <Badge type="info" text="模块 1.2" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：深入掌握模型配置、消息类型、结构化输出和流式输出

**核心知识点**：
- 模型参数配置（temperature、max_tokens 等）
- 消息类型详解（SystemMessage、HumanMessage、AIMessage）
- 结构化输出（Structured Output）
- 流式输出（Streaming）
- 工具调用基础（Tool Calling）
:::

> 原始完整文件：`lesson02_models_and_messages.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：模型参数配置详解** | 掌握模型的各种配置参数 | `python demos/lesson02/example_1.py` |
| 2 | **示例 2：消息类型与多轮对话** | 深入理解不同类型的消息及其用法 | `python demos/lesson02/example_2.py` |
| 3 | **示例 3：结构化输出（Structured Output）** | 让 AI 按照指定格式返回数据 | `python demos/lesson02/example_3.py` |
| 4 | **示例 4：流式输出（Streaming）** | 实现实时输出，提升用户体验 | `python demos/lesson02/example_4.py` |
| 5 | **示例 5：综合实战 - 智能数据分析助手** | 综合运用所有知识，创建生产级 Agent | `python demos/lesson02/example_5.py` |

## 示例 1：模型参数配置详解

::: info 示例说明
**目标**：掌握模型的各种配置参数

**要点**：
- temperature：控制输出随机性
- max_tokens：限制输出长度
- timeout：超时设置
- 不同参数对输出的影响
:::

**单独运行此示例**（共 88 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_1.py
```

<<< @/../demos/lesson02/example_1.py

## 示例 2：消息类型与多轮对话

::: info 示例说明
**目标**：深入理解不同类型的消息及其用法

**要点**：
- SystemMessage：系统指令
- HumanMessage：用户消息
- AIMessage：AI 回复（可手动构建）
- 多轮对话历史管理
:::

**单独运行此示例**（共 80 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_2.py
```

<<< @/../demos/lesson02/example_2.py

## 示例 3：结构化输出（Structured Output）

::: info 示例说明
**目标**：让 AI 按照指定格式返回数据

**要点**：
- 使用 dataclass 定义输出格式
- response_format 参数
- 结构化数据的应用场景
:::

**单独运行此示例**（共 123 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_3.py
```

<<< @/../demos/lesson02/example_3.py

## 示例 4：流式输出（Streaming）

::: info 示例说明
**目标**：实现实时输出，提升用户体验

**要点**：
- stream() 方法
- 实时显示生成内容
- 流式输出的应用场景
:::

**单独运行此示例**（共 125 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_4.py
```

<<< @/../demos/lesson02/example_4.py

## 示例 5：综合实战 - 智能数据分析助手

::: info 示例说明
**目标**：综合运用所有知识，创建生产级 Agent

**要点**：
- 模型参数配置
- 多工具协作
- 结构化输出
- 流式输出
- 完整的实战项目
:::

**单独运行此示例**（共 164 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson02/example_5.py
```

<<< @/../demos/lesson02/example_5.py
