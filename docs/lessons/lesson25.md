---
title: "Lesson 25: ACP 与 MCP 协议"
description: "掌握 ACP（Agent Client Protocol）和 MCP（Model Context Protocol）的核心概念与集成方法"
outline: [2, 3]
---

# Lesson 25：ACP 与 MCP 协议

<LessonHeader slug="lesson25" stage="第六阶段：Deep Agents 框架" module-code="7.1 &amp; 7.2" difficulty="架构" duration="约 40 分钟" :demo-count="6" source-file="lesson25_deepagents_acp_mcp.py" prerequisite="L24 记忆与权限控制" prerequisite-link="/lessons/lesson24" :apis="[&quot;MCP (Model Context Protocol)&quot;, &quot;ACP (Agent Client Protocol)&quot;, &quot;stdio / HTTP Transport&quot;, &quot;Multimodal&quot;]" />

## 核心概念导读

生态互联的时代，不需要为每个外部服务重复造工具轮子！本课详解两大开放协议：**MCP**（让 Agent 标准化接入任意外部数据源和工具服务器，含本仓库自带的 `mcp_server_stdio.py` / `mcp_server_http.py`）与 **ACP**（标准化 Agent 客户端通信协议），并展示工具拦截器与多模态输入实践。

::: tip 本课学习目标与知识点
**学习目标**：掌握 ACP（Agent Client Protocol）和 MCP（Model Context Protocol）的核心概念与集成方法

**核心知识点**：
- ACP 协议：将 Deep Agents 暴露给 IDE/编辑器
- MCP 协议：标准化 LLM 工具与上下文提供方式
- MultiServerMCPClient 连接多个 MCP 服务器
- 工具、资源、提示词的加载与使用
- 工具拦截器与状态管理
:::

## 架构与执行脉络

```text
Deep Agent ◀── MCP Client ──▶ MCP Server (stdio / HTTP)
     │                              ├── 本地文件 / 计算器工具
     │                              └── 第三方 API / 搜索服务
     ▼
ACP Server ◀── 标准化协议 ──▶ IDE / 外部客户端
```

## 本课 Demo 列表

> 原始完整文件 `lesson25_deepagents_acp_mcp.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：ACP 协议 - 将 Deep Agent 暴露给 IDE** | 掌握 ACP 的核心概念与服务端配置 | `python demos/lesson25/example_1.py` |
| 2 | **示例 2：MCP 协议 - 连接多个 MCP 服务器** | 掌握 MCP 的核心概念与 MultiServerMCPClient 使用 | `python demos/lesson25/example_2.py` |
| 3 | **示例 3：MCP 核心功能 - 工具、资源与提示词** | 掌握 MCP 的工具、资源和提示词加载方法 | `python demos/lesson25/example_3.py` |
| 4 | **示例 4：MCP 高级功能 - 工具拦截器（洋葱模型）** | 掌握拦截器的工作原理与实际应用 | `python demos/lesson25/example_4.py` |
| 5 | **示例 5：综合实战 - 自定义 MCP 服务器与诱导功能** | 掌握如何创建自定义 MCP 服务器和使用诱导功能 | `python demos/lesson25/example_5.py` |
| 6 | **示例 6：实战 - 连接 bing-cn-mcp-server（必应中文搜索）** | 掌握如何连接真实的第三方 MCP 服务器 | `python demos/lesson25/example_6.py` |

## 示例 1：ACP 协议 - 将 Deep Agent 暴露给 IDE

::: info 示例说明
**目标**：掌握 ACP 的核心概念与服务端配置

**要点**：
- ACP 协议简介（Agent Client Protocol）
- AgentServerACP 服务器类
- stdio 通信模式
- IDE 集成配置（Zed/VS Code/JetBrains）
:::

**单独运行此示例**（共 77 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson25/example_1.py
```

<<< @/../demos/lesson25/example_1.py

## 示例 2：MCP 协议 - 连接多个 MCP 服务器

::: info 示例说明
**目标**：掌握 MCP 的核心概念与 MultiServerMCPClient 使用

**要点**：
- MCP 协议简介（Model Context Protocol）
- MultiServerMCPClient 连接多服务器
- stdio 和 HTTP 传输方式
- 工具加载与代理创建
- MCP vs Tools vs Skills 对比分析
:::

**单独运行此示例**（共 235 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson25/example_2.py
```

<<< @/../demos/lesson25/example_2.py

## 示例 3：MCP 核心功能 - 工具、资源与提示词

::: info 示例说明
**目标**：掌握 MCP 的工具、资源和提示词加载方法

**要点**：
- 工具加载与结构化内容
- 资源加载（Blob 对象）
- 提示词加载与参数化
- 多模态内容支持
:::

**单独运行此示例**（共 139 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson25/example_3.py
```

<<< @/../demos/lesson25/example_3.py

## 示例 4：MCP 高级功能 - 工具拦截器（洋葱模型）

::: info 示例说明
**目标**：掌握拦截器的工作原理与实际应用

**要点**：
- 拦截器的"洋葱"执行模型
- 多个拦截器的 before/after 执行顺序
- 拦截器的实际应用场景（重试、日志、回退）
:::

**单独运行此示例**（共 180 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson25/example_4.py
```

<<< @/../demos/lesson25/example_4.py

## 示例 5：综合实战 - 自定义 MCP 服务器与诱导功能

::: info 示例说明
**目标**：掌握如何创建自定义 MCP 服务器和使用诱导功能

**要点**：
- 使用 FastMCP 创建自定义服务器
- stdio 和 HTTP 传输服务器示例
- 诱导功能（Elicitation）
- 完整集成流程
:::

**单独运行此示例**（共 144 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson25/example_5.py
```

<<< @/../demos/lesson25/example_5.py

## 示例 6：实战 - 连接 bing-cn-mcp-server（必应中文搜索）

::: info 示例说明
**目标**：掌握如何连接真实的第三方 MCP 服务器

**要点**：
- stdio 模式连接本地 MCP 服务器
- HTTP 模式连接远程 MCP 服务器
- 使用必应搜索工具进行网络搜索
- 实际项目中的 MCP 集成
:::

**单独运行此示例**（共 154 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson25/example_6.py
```

<<< @/../demos/lesson25/example_6.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 使用 HTTP 模式 MCP Server 时，请先在另一个终端启动 `python mcp_server_http.py`，再运行客户端 Demo。
- stdio 模式的 MCP Server 绝对不要在服务端代码里随意 `print()` 调试日志到 stdout，否则会破坏 JSON-RPC 通信协议（日志应打到 stderr）。
:::

<LessonChecklist slug="lesson25" :items="[&quot;理解 MCP 的 Client-Server 架构以及 `stdio` 与 `HTTP/SSE` 两种传输方式的区别&quot;, &quot;能成功运行本仓库自带的 MCP Server 并让 Agent 动态发现和调用远端工具&quot;, &quot;了解 ACP 协议在 Agent 与外部客户端（如 IDE）解耦中的作用&quot;]" challenge="在 `mcp_server_stdio.py` 中新增一个自定义工具函数，不改动 Agent 业务提示词，直接运行客户端验证 Agent 是否自动发现并调用它。" />
