---
title: "01 手写 Streamable HTTP"
description: "初学者友好的 Streamable HTTP 学习笔记：不依赖 MCP SDK，用 FastAPI + 原生 Node fetch 从零理解 JSON/SSE 自适应响应与流式取消"
outline: [2, 3]
---

# 第 01 章：从零手写 Streamable HTTP

> **学习参考源码**：[coder-thor/mini-sql-mcp (`01-streamable-http`)](https://github.com/coder-thor/mini-sql-mcp/releases/tag/01-streamable-http)  
> **本地代码目录**：`agent/01-streamable-http/`（包含 `server/` 与 `client/`，可直接运行）  
> **难度定位**：初学者友好 · 零 MCP SDK 依赖 · 约 25 分钟

::: tip 一句话记住这一章
**Streamable HTTP 的本质，就是客户端永远只发同一个 `POST /mcp` 请求，服务端根据任务快慢做一次 `if / else`：**
- **快任务** → 直接返回普通 **JSON**；
- **慢任务** → 把这次 HTTP 回复升级成 **SSE 流（`text/event-stream`）**，边干活边推送进度，干完再推最终结果。
:::

---

## 1. 为什么诞生 Streamable HTTP？（9 张图推演全过程）

> 💡 **提示**：下方所有原版笔记图均支持**点击放大查看**、滚轮缩放与 `← / →` 翻页。

### 1.1 开场：MCP 远程通信摆在面前的 3 种选择

当 MCP Client 和 MCP Server 隔着网络通信时，官方能选的交互方式其实无非就 3 种：**① 普通 HTTP**（一问一答）、**② WebSocket**（长连接双向随时说）、**③ SSE**（服务端单向推送）。

![00 开场：当时摆在面前的选择](/images/agent/01-streamable-http/00-three-choices.png)

### 1.2 用同一个真实 Prompt 检验这 3 种方案

假设用户在 Claude 里说：**“帮我看下 `#42` 这个 issue，再把最近 3 个月合进 main 的 PR 汇总一下”**——Claude 会让 GitHub MCP Server 做两件耗时完全不同的事：
- **第 1 件（快）**：查 `#42` issue，瞬间返回；
- **第 2 件（慢）**：汇总几百个 PR，要跑一分钟，用户希望实时看到进度（`已读 120 / 450`）。

![01 同一个 prompt：在 Claude 里用 GitHub MCP](/images/agent/01-streamable-http/01-one-prompt.png)

### 1.3 选择一：普通 HTTP（一问一答）——慢任务很痛苦

查 issue 一问一答很合适，但遇到耗时任务就抓瞎了：服务端不会主动开口，不轮询会干等超时，轮询又得把一个工具拆成“开始 + 反复问好了没”。

![02 选择一：普通 HTTP，一问一答](/images/agent/01-streamable-http/02-plain-http.jpg)

### 1.4 选择二：WebSocket 长连接——每次调用都背建连成本

WebSocket 确实能推进度，但就像“问一句几点吃饭也得先拨号等接通”，开销太重：

![03 选择二：WebSocket 这类长连接](/images/agent/01-streamable-http/03-websocket.jpg)

MCP 官方提案（PR #206）明确列出了**不用 WebSocket 的 3 个核心原因**：① 当 RPC 用太浪费；② 浏览器里 `new WebSocket(url)` 无法带 `Authorization` 请求头；③ 只有 `GET` 能升级成 WebSocket，而 MCP 请求是 `POST`，被迫多走一步。

![04 为什么不用 WebSocket：官方提案原话](/images/agent/01-streamable-http/04-why-not-websocket.jpg)

### 1.5 选择三：SSE——开销低，但“只能问一次”？

SSE 本质上就是一个普通的 HTTP 响应（不需要握手升级协议，开一条非常便宜；且用 `fetch` 发 `POST` 一样能收 SSE），缺点是连接打开后只能服务端单向推、客户端不能再发第二个问题：

![05 SSE：同样是长连接，开销还低](/images/agent/01-streamable-http/05-sse.jpg)

**换个思路：既然开一条 SSE 这么便宜，那能不能把 SSE 当 HTTP 玩——每个问题开一条，刚好一问一条？**

![06 那能不能把 SSE 当 HTTP 玩？](/images/agent/01-streamable-http/06-sse-as-http.png)

### 1.6 最后一步进化：短请求直接回 JSON，长请求才升 SSE！

查 issue 这种一下就能给完结果的短请求，其实连 SSE 都没必要开！更关键的是：**一个请求是短是长，Client 发的时候并不知道，只有 Server 干活时才知道。** 所以决定权交给服务端——**同一个 `POST /mcp`，快就直接回 JSON，慢就把这次回复变成 SSE 流：**

![07 等等：短请求也开个 SSE？](/images/agent/01-streamable-http/07-short-request.jpg)

于是 **2025-03-26，Streamable HTTP 正式诞生**（取代早期需要常驻 `GET /sse + POST /messages` 的旧版方案）：
> **只有一个窗口 `/mcp`：现成的直接递给你（JSON），要现做的给你个取餐器好了震你（SSE 流）。`Streamable = 能流式回复，但不是必须`。**

![08 2025-03-26：Streamable HTTP 诞生](/images/agent/01-streamable-http/08-streamable-http.jpg)

---

## 2. 本节手写代码的 3 个演示场景

本节手写的代码包含 **3 个演示场景**，看懂下面三张流程，代码就懂了一大半：

### 场景 A：快任务（`get_issue`）——直接回 JSON

```text
客户端 (client.ts)                                服务端 (server.py)
   │                                                    │
   │── POST /mcp ──────────────────────────────────────▶│
   │   Accept: application/json, text/event-stream      │
   │   Body: { "tool": "get_issue", "arguments": ... }  │
   │                                                    │ 查 TOOLS 表：streaming = False
   │                                                    │ 直接执行 get_issue()
   │◀─ HTTP 200 ────────────────────────────────────────│
   │   Content-Type: application/json                   │
   │   Body: { "result": { "number": 42, ... } }        │
```

### 场景 B：慢任务（`summarize_prs`）——同一条请求升级为 SSE 流

```text
客户端 (client.ts)                                服务端 (server.py)
   │                                                    │
   │── POST /mcp ──────────────────────────────────────▶│
   │   Accept: application/json, text/event-stream      │
   │   Body: { "tool": "summarize_prs", ... }           │
   │                                                    │ 查 TOOLS 表：streaming = True
   │◀─ HTTP 200 (响应头先回来，连接保持打开) ──────────────│
   │   Content-Type: text/event-stream                  │
   │                                                    │
   │◀─ event: progress / data: 已读 50 / 450 个 PR ──────│ (每 0.6s 推一次进度)
   │◀─ event: progress / data: 已读 100 / 450 个 PR ─────│
   │   ...                                              │
   │◀─ event: result   / data: { "summary": "..." } ────│ (推完最终结果，关闭流)
```

### 场景 C：中途取消（`--cancel`）——关掉流 = 取消任务

```text
客户端 (client.ts)                                服务端 (server.py)
   │◀─ progress #1 (50 / 450) ──────────────────────────│
   │◀─ progress #2 (100 / 450) ─────────────────────────│
   │                                                    │
   │── controller.abort() 主动断开连接 ─────────────────▶│ 触发 asyncio.CancelledError
   │   (控制台打印：流已关闭)                             │ 停止后续循环，立刻释放资源！
```

---

## 3. 初学者前置知识小课堂

如果你是第一次接触异步流式编程，下面这 **4 个概念** 提前扫盲，看源码时就不会发懵：

### ① SSE（Server-Sent Events）数据到底长什么样？
SSE 并不是什么神秘的二进制协议，它就是**纯文本**！服务端只需要把响应头设为 `Content-Type: text/event-stream`，然后按固定格式一段一段往外写字符串：

```text
event: progress
data: {"done": 50, "total": 450, "message": "已读 50 / 450 个 PR"}

event: result
data: {"summary": "最近 3 个月合进 main 的 450 个 PR..."}

```

> **关键细节**：每条事件以**两个连续换行 `\n\n`** 结尾！客户端就是靠找 `\n\n` 来判断“一条完整事件收齐了”。

### ② Python 的 `async def` + `yield`（异步生成器）
普通函数用 `return` 一次性交出结果并结束函数；而带 `yield` 的异步函数就像一个**“边做边吐数据”的流水线**：
- 每次执行到 `yield Progress(...)`，就把当前进度吐给外层，并**暂停在这里**；
- 外层的 `async for item in tool.handler(arguments):` 拿到这个 `item` 立刻发给客户端；
- 发完后，再回到函数里继续下一轮 `for` 循环，直到全部 `yield` 完才真正结束。

### ③ 为什么客户端解析 SSE 要用 `buffer` 拼接？
网络传输底层是按数据包（chunk）切分发送的。你从 `fetch` 的 `res.body` 里读到的一个 `chunk`，可能只包含半条 SSE 消息，也可能一次粘了两条半消息。
所以客户端必须准备一个 `buffer` 字符串：
1. 每收到一块新数据，解码后拼到 `buffer` 末尾；
2. 只要 `buffer` 里能找到 `\n\n`，就把前面完整的一块切出来解析；
3. 剩下的半截继续留在 `buffer` 里，等下一块数据来了再拼。

### ④ `AbortController` 为什么能取消服务端任务？
客户端把 `AbortController` 的 `signal` 传给 `fetch`。一旦调用 `controller.abort()`，底层 HTTP 连接会被直接关闭；FastAPI / Uvicorn 检测到客户端断开后，会自动向正在运行的流式生成器抛出 `asyncio.CancelledError`，服务端就能立刻停止后面的无效计算。

---

## 4. 源码逐块拆解

### 4.1 服务端核心逻辑（`server/server.py`）

#### 第一步：给每个工具标明是否需要流式返回
服务端通过一个 `TOOLS` 字典集中管理所有工具。**是不是长任务、要不要开 SSE，完全由服务端决定**，客户端不需要提前猜：

```python
@dataclass
class Tool:
    handler: Callable[[dict[str, Any]], Awaitable[dict[str, Any]]] | Callable[[dict[str, Any]], AsyncIterator[Any]]
    streaming: bool

TOOLS = {
    "get_issue": Tool(handler=get_issue, streaming=False),       # 快任务：直接回 JSON
    "summarize_prs": Tool(handler=summarize_prs, streaming=True), # 慢任务：走 SSE 流
}
```

#### 第二步：核心入口 `POST /mcp` —— 一次 `if / else` 分流
这就是 Streamable HTTP 最核心的 15 行代码：

```python
@app.post("/mcp")
async def mcp_endpoint(request: Request) -> Response:
    body = await request.json()
    name = body.get("tool")
    arguments = body.get("arguments") or {}
    tool = TOOLS.get(name)
    if tool is None:
        return JSONResponse({"error": f"未知工具：{name}"}, status_code=404)

    # 1. 快任务：直接返回普通 JSON
    if not tool.streaming:
        print(f"[server] {name}：直接回 JSON")
        return JSONResponse({"result": await tool.handler(arguments)})

    # 2. 慢任务：把这次响应升级成 SSE 流
    print(f"[server] {name}：这次回复改成 SSE 流")
    return StreamingResponse(
        stream_tool_call(name, tool, arguments),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
```

#### 第三步：把进度与结果包装成 SSE，并捕获取消信号
`stream_tool_call` 遍历工具吐出的每一项：如果是 `Progress` 对象就发 `event: progress`，否则发 `event: result`；如果客户端中途断开，捕获 `asyncio.CancelledError` 打印日志并退出：

```python
def sse_event(event: str, data: dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

async def stream_tool_call(name: str, tool: Tool, arguments: dict[str, Any]) -> AsyncIterator[str]:
    try:
        async for item in tool.handler(arguments):
            if isinstance(item, Progress):
                print(f"[server] {name} 推进度：{item.message}")
                yield sse_event("progress", {"done": item.done, "total": item.total, "message": item.message})
            else:
                print(f"[server] {name} 推最终结果，关闭流")
                yield sse_event("result", item)
    except asyncio.CancelledError:
        print(f"[server] {name}：客户端关掉了流，等于取消请求，停止干活")
        raise
```

---

### 4.2 客户端核心逻辑（`client/client.ts`）

#### 第一步：告诉服务端“两种我都接”，再按 `Content-Type` 处理
客户端发请求时，在 Header 里带上 `Accept: application/json, text/event-stream`。拿到响应后，只看响应头的 `Content-Type` 来决定怎么读：

```ts
const res = await fetch(ENDPOINT, {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json, text/event-stream",
  },
  body: JSON.stringify({ tool, arguments: args }),
  signal: options.signal,
});

const contentType = res.headers.get("content-type") ?? "";

// 情况 1：服务端直接回了 JSON
if (contentType.startsWith("application/json")) {
  const body = await res.json();
  if (!res.ok) throw new Error(body.error);
  return body.result;
}

// 情况 2：服务端回的是 SSE 流
if (contentType.startsWith("text/event-stream") && res.body) {
  for await (const { event, data } of readSse(res.body)) {
    if (event === "progress") options.onProgress?.(data);
    if (event === "result") return data;
  }
  throw new Error("SSE 流结束了，但没有收到结果");
}
```

#### 第二步：手写零依赖 SSE 解析器 `readSse`
用 `TextDecoder` 的 `{ stream: true }` 防止中文多字节字符被截断，再不断按 `\n\n` 切出完整事件块，提取 `event:` 和 `data:` 并 `JSON.parse`：

```ts
async function* readSse(body: ReadableStream<Uint8Array>): AsyncGenerator<SseEvent> {
  const decoder = new TextDecoder();
  let buffer = "";
  for await (const chunk of body) {
    buffer = (buffer + decoder.decode(chunk, { stream: true })).replace(/\r\n/g, "\n");
    let end: number;
    while ((end = buffer.indexOf("\n\n")) !== -1) {
      const block = buffer.slice(0, end);
      buffer = buffer.slice(end + 2);
      let event = "message";
      const data: string[] = [];
      for (const line of block.split("\n")) {
        if (line.startsWith("event:")) event = line.slice(6).trim();
        else if (line.startsWith("data:")) data.push(line.slice(5).trimStart());
      }
      if (data.length) yield { event, data: JSON.parse(data.join("\n")) };
    }
  }
}
```

#### 第三步：客户端主动取消演示 `demoCancel`
收到第 2 条进度时立刻调用 `controller.abort()`，并捕获 `AbortError`：

```ts
const controller = new AbortController();
let received = 0;
try {
  await callTool("summarize_prs", { months: 3 }, {
    signal: controller.signal,
    onProgress: (progress) => {
      printProgress(progress);
      if (++received === 2) controller.abort();
    },
  });
} catch (error) {
  if ((error as Error).name !== "AbortError") throw error;
  console.log("  ✗ 流已关闭：关掉流本身就是取消，去看服务端日志");
}
```

---

## 5. 本地动手跑一遍

::: info 环境要求
- **服务端**：Python >= 3.12 + `uv`（或已安装 `fastapi` 和 `uvicorn`）
- **客户端**：Node.js >= 23.6（支持直接运行 `.ts` 文件，无需 `tsx` 或 `tsc`）
:::

### 步骤 1：启动服务端（终端 1）

```bash
cd agent/01-streamable-http/server
uv run server.py
```

看到 `Uvicorn running on http://127.0.0.1:8000` 就说明服务起来了。

### 步骤 2：运行正常演示（终端 2）

```bash
cd agent/01-streamable-http/client
npm start
```

你会看到客户端依次调用两个工具，**同一个接口 `/mcp` 返回了两种完全不同的 `Content-Type`**：

```text
========== 1. 查 issue：快的，服务端直接回 JSON ==========
  → POST /mcp  {"tool":"get_issue","arguments":{"number":42}}
  ← HTTP 200  Content-Type: application/json
{ number: 42, title: '登录页偶发 500', state: 'open', author: 'octocat', comments: 7 }

========== 2. 汇总 PR：慢的，服务端把这次回复变成 SSE 流 ==========
  → POST /mcp  {"tool":"summarize_prs","arguments":{"months":3}}
  ← HTTP 200  Content-Type: text/event-stream; charset=utf-8
  ⋯ 已读 50 / 450 个 PR
  ⋯ 已读 100 / 450 个 PR
  ...
  ⋯ 已读 450 / 450 个 PR
{ summary: '最近 3 个月合进 main 的 450 个 PR：功能 210 个，修复 180 个，其他 60 个' }
```

### 步骤 3：体验中途取消（终端 2）

```bash
npm run cancel
```

客户端收到第 2 条进度后会自动断开，切回 **终端 1（服务端）**，你会看到：

```text
[server] summarize_prs：这次回复改成 SSE 流
[server] summarize_prs 推进度：已读 50 / 450 个 PR
[server] summarize_prs 推进度：已读 100 / 450 个 PR
[server] summarize_prs：客户端关掉了流，等于取消请求，停止干活
```

---

## 6. 完整源码参考

### 服务端 `agent/01-streamable-http/server/server.py`

<<< @/../agent/01-streamable-http/server/server.py

### 服务端依赖 `agent/01-streamable-http/server/pyproject.toml`

<<< @/../agent/01-streamable-http/server/pyproject.toml

### 客户端 `agent/01-streamable-http/client/client.ts`

<<< @/../agent/01-streamable-http/client/client.ts

### 客户端配置 `agent/01-streamable-http/client/package.json`

<<< @/../agent/01-streamable-http/client/package.json

---

## 7. 初学者常见问题 & 避坑指南

::: warning 踩坑与进阶思考
1. **为什么要加响应头 `Cache-Control: no-cache` 和 `X-Accel-Buffering: no`？**  
   因为生产环境前面经常有 Nginx 或反向代理，默认会把响应攒到一定大小才转发给浏览器，导致你的 SSE 流“卡住半天然后一次性全弹出来”。加上这两个头就是告诉代理：**不要缓冲，来一条立刻发一条！**
2. **运行 `npm start` 报错不支持 `.ts` 怎么办？**  
   请用 `node -v` 检查版本。Node 22.18+ / 23.6+ 才默认开启了原生 TypeScript 类型剥离；如果版本较低，升级到 Node 24（或用 `npx tsx client.ts` 运行）。
3. **这和真实的 MCP Streamable HTTP 协议还差什么？**  
   本节为了让你看清传输层本质，刻意省去了协议细节。真实的 MCP 在此基础上还会加上：
   - **JSON-RPC 2.0 报文格式**（`jsonrpc: "2.0"`, `id`, `method`, `params`）
   - **初始化握手**（`initialize` / `notifications/initialized`）与工具发现（`tools/list`）
   - **会话管理**（`Mcp-Session-Id` 请求头）与断线续传（`Last-Event-ID`）
:::

## 8. 学完自测清单

合上代码，试着回答下面 4 个问题，如果都能用自己的话讲清楚，这一章就真正掌握了：

- [ ] 为什么说 Streamable HTTP 的本质是服务端对同一个 `POST /mcp` 做了一次 `if / else`？
- [ ] 客户端是怎么判断这次调用返回的是普通 JSON 还是 SSE 流的？
- [ ] 在 SSE 协议里，两条事件之间靠什么分隔？为什么客户端必须维护一个 `buffer`？
- [ ] 当客户端调用 `controller.abort()` 时，服务端是如何感知并停止后台任务的？
