---
title: "Lesson 03: 工具高级用法"
description: "掌握工具的高级定义技巧和运行时上下文访问"
outline: [2, 3]
---

# Lesson 03：工具高级用法

<Badge type="tip" text="第一阶段：基础入门" /> <Badge type="info" text="模块 1.3" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握工具的高级定义技巧和运行时上下文访问

**核心知识点**：
- 工具定义的最佳实践
- 自定义工具名称和描述
- 高级参数 schema（Pydantic）
- 运行时上下文访问（ToolRuntime）
- 工具错误处理
:::

> 原始完整文件：`lesson03_tools_advanced.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：工具定义的最佳实践** | 掌握工具定义的多种方式和最佳实践 | `python demos/lesson03/example_1.py` |
| 2 | **示例 2：高级参数 Schema（Pydantic）** | 使用 Pydantic 定义复杂的工具参数 | `python demos/lesson03/example_2.py` |
| 3 | **示例 3：运行时上下文访问（ToolRuntime）** | 掌握工具如何访问运行时信息 | `python demos/lesson03/example_3.py` |
| 4 | **示例 4：工具错误处理** | 掌握工具错误处理的最佳实践 | `python demos/lesson03/example_4.py` |
| 5 | **示例 5：综合实战 - 电商客服助手** | 综合运用所有工具知识，创建生产级客服 Agent | `python demos/lesson03/example_5.py` |

## 示例 1：工具定义的最佳实践

::: info 示例说明
**目标**：掌握工具定义的多种方式和最佳实践

**要点**：
- 基础工具定义（@tool 装饰器）
- 自定义工具名称
- 自定义工具描述
- 类型提示的重要性
:::

**单独运行此示例**（共 133 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_1.py
```

<<< @/../demos/lesson03/example_1.py

## 示例 2：高级参数 Schema（Pydantic）

::: info 示例说明
**目标**：使用 Pydantic 定义复杂的工具参数

**要点**：
- Pydantic BaseModel 定义参数
- Field 添加参数描述和默认值
- Literal 类型限制输入选项
:::

**单独运行此示例**（共 199 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_2.py
```

<<< @/../demos/lesson03/example_2.py

## 示例 3：运行时上下文访问（ToolRuntime）

::: info 示例说明
**目标**：掌握工具如何访问运行时信息

**要点**：
- ToolRuntime 的使用
- 访问对话历史（state）
- 访问用户上下文（context）
- 流式写入（stream_writer）
:::

**单独运行此示例**（共 341 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_3.py
```

<<< @/../demos/lesson03/example_3.py

## 示例 4：工具错误处理

::: info 示例说明
**目标**：掌握工具错误处理的最佳实践

**要点**：
- 工具内部异常处理
- 返回错误信息给 AI
- 使用 ToolMessage 处理错误
:::

**单独运行此示例**（共 137 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_4.py
```

<<< @/../demos/lesson03/example_4.py

## 示例 5：综合实战 - 电商客服助手

::: info 示例说明
**目标**：综合运用所有工具知识，创建生产级客服 Agent

**要点**：
- 复杂工具定义（Pydantic Schema）
- 运行时上下文访问
- 错误处理
- 多工具协作
:::

**单独运行此示例**（共 219 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson03/example_5.py
```

<<< @/../demos/lesson03/example_5.py
