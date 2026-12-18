---
title: "00 什么是 MCP？"
description: "Agent 学习专栏先导课：从 Function Calling 的痛点出发，用 11 张图彻底搞懂为什么需要 MCP、Host/Client/Server 三大概念与完整调用链路"
outline: [2, 3]
---

# 第 00 章：什么是 MCP？（先导篇）

> **课程定位**：本专栏的**第一节入门先导课**。在动手写 Streamable HTTP、Stdio 和 JSON-RPC 2.0 之前，先用 11 张逻辑递进的图，彻底搞懂 **MCP（Model Context Protocol）** 到底是为了解决什么问题而诞生的。  
> **难度定位**：零基础友好 · 图文精读 · 约 15 分钟

::: tip 一句话先看懂 MCP
**MCP 就像 AI 世界的 USB-C 统一接口标准**：以前每个 AI 应用对接每个外部工具都要单独写一套代码（`N × M` 份重复劳动）；有了 MCP 之后，**第三方厂商只按统一标准写一次 MCP Server，所有支持 MCP 的 AI 应用（Cursor、Claude、ChatGPT 等）就能直接即插即用。**
:::

---

## 1. 回顾：Function Calling 的局限

在还没有 MCP 的时候，我们给大模型接工具靠的是 **Function Calling**（比如写一个“原神小助手” Agent，里面写好 `get_character`、`get_weapon`、`get_artifact` 三个函数）：

1. Agent 程序把函数列表作为 `tools` 交给 LLM；
2. LLM 判断需要查资料，返回 Function Calling 请求；
3. Agent 程序执行自己框里对应的函数，拿到结果；
4. 把结果交回给 LLM，由 LLM 整理回答给用户。

![00 回顾：function calling](/images/agent/00-what-is-mcp/00-function-calling.png)

> **核心痛点**：框里的每个函数都必须由我们亲自撰写——**能力写死在 Agent 程序里，每想加一个新能力，就得改自己的代码。**

---

## 2. 设想：如果没有 MCP，AI 团队会陷入什么困境？

假如 Claude 刚上线时只内置了 3 个文件操作工具，用户开始不断提新需求：“能帮我发邮件吗？”“能看 GitHub Issue、提 PR 吗？”

如果没有统一标准，Claude 工程师只能每来一个需求就重复一轮：**熬夜研究别家 API 文档 → 手写对应 tool → 发布新版本上线**。代码里的 tool 越堆越多：3 个 → 5 个 → 7 个……

![01 设想：如果没有 MCP，Claude 团队会怎样](/images/agent/00-what-is-mcp/01-without-mcp.jpg)

很快开发老大就会发现：**这完全不对劲！** 今天 GitHub、明天 Gmail、后天 ClickHouse、大后天 Docker，还有 Slack、Notion、Figma、Jira、Postgres、飞书、Stripe、Salesforce、钉钉……全世界几千个产品，难道 Claude 要内置几千上万个 tool 吗？

![02 开发老大：这不对劲](/images/agent/00-what-is-mcp/02-too-many-tools.png)

---

## 3. 暴露出来的两个问题与破局思路

把上面的困境拆开看，其实暴露出**两个根本问题**，对应**两个解决思路**：

1. **谁最懂第三方产品的接口？** → 羊毛出在羊身上，**别家的接口应该由别家自己的开发来写**，而不是让 AI Agent 工程师到处啃外部文档。
2. **Agent 本身越来越臃肿怎么办？** → AI 应用只保留轻量的核心能力，其他外部能力统一做成**扩展 / 插件**，由用户按需安装。

结论很明确：**按市场规律，这些 tool 应该由第三方公司自己产出。**

![03 暴露出来的两个问题](/images/agent/00-what-is-mcp/03-two-problems.jpg)

---

## 4. 只做自家插件还不够：N × M 的死结

既然让第三方公司自己写插件，那直接做个“Claude 插件系统”行不行？

不行！站在第三方公司（比如 GitHub）的角度想：今天 Claude 来让我写一份插件，明天 ChatGPT 来要一份，后天 Cursor 又来要一份……**`N 个工具 × M 个 AI 应用 = N × M 份对接`**，没有哪家厂商愿意伺候这么多互不兼容的插件规范（OpenAI 2023 年的 ChatGPT Plugins 就因此被放弃了）。

![04 但只做 Claude 插件，还不够](/images/agent/00-what-is-mcp/04-n-times-m.jpg)

---

## 5. 真正的解法：大家约定一个开放标准（MCP）

想要把 `N × M` 降成 `N + M`，唯一的解法就是**所有 AI 厂商坐下来约定同一套插件标准**——规定清楚两件事：
- 插件怎么告诉 AI 应用自己有哪些 `tool`；
- AI 应用怎么去调用这些 `tool`。

从此以后，**第三方厂商只需要按 MCP 标准写一次，所有守约定的 AI 应用（Claude、ChatGPT、Cursor……）都能直接用**！

![05 真正的解法：大家约定一个插件标准](/images/agent/00-what-is-mcp/05-open-standard.jpg)

---

## 6. 官方定义与架构原文

2024 年 11 月 25 日，Anthropic 正式开源了 **MCP（Model Context Protocol，模型上下文协议）**。回看官方公告原文，讲的正是上面我们推导出来的痛点与解法：

![06 官方原文：2024 年 11 月 25 日 Anthropic 开源 MCP](/images/agent/00-what-is-mcp/06-official-what-is-mcp.jpg)

官方给出的架构也只有一句话：**开发者既可以通过 MCP Server 把自己的数据和能力暴露出去，也可以开发连接这些 Server 的 AI 应用（MCP Client）。**

![07 官方给出的解法和架构](/images/agent/00-what-is-mcp/07-official-solution.jpg)

---

## 7. MCP 规定的 3 个基本概念（必背）

把官方的架构拆开看，MCP 里有三个非常容易混淆、但必须分清的角色：

| 概念 | 是什么？ | 职责与关系 |
| :--- | :--- | :--- |
| **MCP Host** | **AI 应用本身**（如 Cursor、Claude、ChatGPT、豆包、WorkBuddy） | 负责界面交互、管理用户对话、调用 LLM，同时是所有 Client 的宿主 |
| **MCP Client** | **Host 内部的一段连接代码**（不是单独的软件） | **一个 Client 只一对一连接一个 Server**，不同 Client 之间互相隔离 |
| **MCP Server** | **厂商给自家产品做完 AI 适配后的服务程序**（如 GitHub / Gmail / Notion MCP Server） | 专门对外暴露工具与数据能力，**不碰大模型** |

![08 MCP 规定的 3 个基本概念](/images/agent/00-what-is-mcp/08-three-concepts.jpg)

---

## 8. MCP 对交互行为的统一约束

过去各家公司的 HTTP API 五花八门：有的 Token 放 Header + JSON Body，有的参数全拼 URL 上，有的还要签名鉴权 + Form 表单。

MCP 把通信规范彻底统一成了两件事（也正好对应本专栏接下来的三章手写实战！）：
1. **统一消息格式**：全部使用 **JSON-RPC 2.0**（详见 [第 03 章：手写 JSON-RPC 2.0](/agent/03-jsonrpc)）
2. **统一传输方式**：官方标准只规定两种——
   - **`stdio`**：本地启动 Server 进程通信（详见 [第 02 章：手写 Stdio](/agent/02-stdio)）
   - **`Streamable HTTP`**：远程走 HTTP 请求，已取代早期的 HTTP+SSE（详见 [第 01 章：手写 Streamable HTTP](/agent/01-streamable-http)）

![09 MCP 对交互行为的约束](/images/agent/00-what-is-mcp/09-protocol-constraints.jpg)

---

## 9. 完整串联：以 GitHub 为例走一遍全流程

最后把前面所有概念串成一条完整链路——假设你在 Cursor 里说一句 **“帮我给这个仓库提个 PR”**：

1. **用户提需求**：输入给 MCP Host（Cursor）；
2. **工具发现**：Host 里的 MCP Client 根据 `mcp.json` 连上 GitHub MCP Server，询问“你有哪些 tool？”；
3. **把 tool 交给 LLM**：Host 把拿到的工具清单和用户需求一起发给 LLM；
4. **LLM 决策**：LLM 决定调用 `create_pull_request` 工具；
5. **调用 tool**：MCP Client 把调用请求发给 GitHub MCP Server；
6. **调原有 API**：GitHub MCP Server 内部再去调用 GitHub 原有的 REST / GraphQL API；
7. **返回结果并回答**：结果原路返回给 Client → Host → LLM，最后由 LLM 整理成自然语言回复给用户。

![10 MCP 架构：以 GitHub 为例，走一遍完整调用](/images/agent/00-what-is-mcp/10-github-architecture.jpg)

::: info 核心心智总结
- **Host 管用户和 LLM** · **Client 只管连 Server** · **Server 不碰模型**
- 第 ③ ④ 步本质上还是开头讲的 **Function Calling**，只不过工具函数从“写死在 Agent 代码里”，搬到了外部独立的 **MCP Server** 里！
:::

---

## 10. 学完自测清单

- [ ] 能用自己的话解释清楚：有了 Function Calling，为什么还需要 MCP？（`N × M → N + M`）
- [ ] 能分清 **MCP Host**、**MCP Client**、**MCP Server** 三者各自的职责，以及 Host 与 Client、Client 与 Server 的数量对应关系。
- [ ] 记住 MCP 统一规定的 **1 种消息格式**（JSON-RPC 2.0）和 **2 种官方传输方式**（`stdio`、`Streamable HTTP`）。

👉 概念全部打通！接下来正式进入动手环节：**[第 01 章：从零手写 Streamable HTTP](/agent/01-streamable-http)**。
