---
title: "Lesson 27: Agent Chat UI 与部署"
description: "学习使用 LangChain 官方开源的 Agent 对话界面"
outline: [2, 3]
---

# Lesson 27：Agent Chat UI 与部署

<Badge type="tip" text="第八阶段：部署与 UI" /> <Badge type="info" text="模块 8" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：学习使用 LangChain 官方开源的 Agent 对话界面

**核心知识点**：
- LangChain UI 概述与核心特性
- 安装与快速启动
- 配置与连接 Agent
- 使用示例与交互流程
- 自定义界面与高级功能
:::

> 原始完整文件：`lesson27_final_agent_chat_ui.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：LangChain UI 概述与核心特性** | 了解 LangChain Agent Chat UI 是什么，能做什么 | `python demos/lesson27/example_1.py` |
| 2 | **示例 2：安装与快速启动** | 掌握 LangChain UI 的安装和启动方法 | `python demos/lesson27/example_2.py` |
| 3 | **示例 3：配置与连接 Agent** | 学会如何配置 UI 以连接自己的 Agent | `python demos/lesson27/example_3.py` |
| 4 | **示例 4：使用示例与交互流程** | 掌握 LangChain UI 的实际使用方法 | `python demos/lesson27/example_4.py` |
| 5 | **示例 5：自定义界面与高级功能** | 学习如何自定义 UI 和使用高级功能 | `python demos/lesson27/example_5.py` |

## 示例 1：LangChain UI 概述与核心特性

::: info 示例说明
**目标**：了解 LangChain Agent Chat UI 是什么，能做什么

**要点**：
- 核心定位：基于 Next.js 的开源对话界面
- 核心能力：实时聊天、工具调用可视化、时间旅行调试、状态分叉
- 兼容性：无缝对接 create_agent 创建的 Agent
- 扩展性：支持生成式 UI，代码开源可自由定制
:::

**单独运行此示例**（共 60 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson27/example_1.py
```

<<< @/../demos/lesson27/example_1.py

## 示例 2：安装与快速启动

::: info 示例说明
**目标**：掌握 LangChain UI 的安装和启动方法

**要点**：
- 方式一：托管版（最快）
- 方式二：本地开发（脚手架）
- 方式三：克隆官方仓库
:::

**单独运行此示例**（共 77 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson27/example_2.py
```

<<< @/../demos/lesson27/example_2.py

## 示例 3：配置与连接 Agent

::: info 示例说明
**目标**：学会如何配置 UI 以连接自己的 Agent

**要点**：
- Graph ID 配置
- Deployment URL 配置
- LangSmith API Key（可选）
- 自动行为与验证
:::

**单独运行此示例**（共 321 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson27/example_3.py
```

<<< @/../demos/lesson27/example_3.py

## 示例 4：使用示例与交互流程

::: info 示例说明
**目标**：掌握 LangChain UI 的实际使用方法

**要点**：
- 启动服务与建立连接
- 开始对话
- 工具调用可视化
- 中断处理
:::

**单独运行此示例**（共 90 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson27/example_4.py
```

<<< @/../demos/lesson27/example_4.py

## 示例 5：自定义界面与高级功能

::: info 示例说明
**目标**：学习如何自定义 UI 和使用高级功能

**要点**：
- 隐藏特定消息类型
- 自定义消息显示逻辑
- 生成式 UI
- 部署到生产环境
:::

**单独运行此示例**（共 139 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson27/example_5.py
```

<<< @/../demos/lesson27/example_5.py
