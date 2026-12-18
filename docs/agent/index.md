---
title: "Agent 学习专栏导读"
description: "面向初学者的 Agent 底层原理与从零手写实战学习笔记"
outline: [2, 3]
---

# Agent 学习专栏

欢迎来到 **Agent 学习** 专栏！

和主线的 LangChain 框架实战课程不同，这个专栏专注于**剥开框架黑盒、从零手写核心机制**——不依赖重型 SDK，用最精简、可直接运行的代码，一步步搞懂现代 AI Agent 与 MCP（Model Context Protocol）底层到底是怎么跑起来的。

::: tip 专栏定位（写给初学者）
- **先讲“为什么”再看代码**：每个章节都先用通俗类比讲清痛点与设计思路，不直接甩源码。
- **附带完整可运行代码**：所有配套代码统一存放在仓库的 `agent/` 目录下，照着命令就能在本地跑出效果。
- **按章节持续迭代**：从传输协议（Streamable HTTP）起步，后续逐步补充 MCP 协议、工具调用、SQL Agent 等手写章节。
:::

## 章节目录

| 章节 | 主题 | 核心内容 | 配套代码目录 |
| :--- | :--- | :--- | :--- |
| 第 00 章 | **[什么是 MCP？（先导篇）](/agent/00-what-is-mcp)** | 图文讲透从 Function Calling 到 MCP 的演进逻辑、Host/Client/Server 三大概念与完整调用链路（含 11 张原版手绘图） | 图文先导课 |
| 第 01 章 | **[手写 Streamable HTTP](/agent/01-streamable-http)** | 理解 MCP 新一代传输协议：一个 `POST /mcp` 接口如何同时兼容普通 JSON 响应与 SSE 流式推送，以及客户端如何取消长任务 | `agent/01-streamable-http/` |
| 第 02 章 | **[手写 Stdio 与双传输层架构](/agent/02-stdio)** | 理解本地父子进程 `stdin/stdout` 通信、日志隔离保护 `stdout`，以及用抽象基类与工厂模式统一 `stdio` 与 `http` | `agent/02-stdio/` |
| 第 03 章 | **[手写 JSON-RPC 2.0 与 MCP 协议栈](/agent/03-jsonrpc)** | 用 Pydantic 校验 JSON-RPC 2.0 报文、消息分发工厂（`initialize` / `tools/list` / `tools/call`），以及手写 `@tool` 装饰器自动生成 `inputSchema` | `agent/03-jsonrpc/` |

## 推荐学习方式

1. **先看概念与流程图**：建立“请求怎么发、响应怎么回”的整体直觉，不要一开始就抠语法细节。
2. **本地把代码跑起来**：开两个终端，一边看服务端日志、一边看客户端输出，亲眼观察流式推送和中途取消的效果。
3. **对照源码拆解复盘**：最后带着底部的自测问题回顾一遍，确保自己能用大白话讲给别人听。

👉 准备好了吗？直接进入 **[第 00 章：什么是 MCP？（先导篇）](/agent/00-what-is-mcp)**。
