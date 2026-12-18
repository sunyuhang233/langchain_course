---
title: "03 手写 JSON-RPC 2.0 与 MCP 协议栈"
description: "初学者友好的 JSON-RPC 2.0 与 MCP 协议学习笔记：用 Pydantic 校验 4 种报文、消息分发工厂、以及手写 @tool 装饰器自动生成 inputSchema"
outline: [2, 3]
---

# 第 03 章：手写 JSON-RPC 2.0 与 MCP 协议栈

> **学习参考源码**：[coder-thor/mini-sql-mcp (`03-jsonrpc`)](https://github.com/coder-thor/mini-sql-mcp/releases/tag/03-jsonrpc)  
> **本地代码目录**：`agent/03-jsonrpc/server/`（可直接运行）  
> **难度定位**：进阶核心 · 完整打通 MCP 握手、工具发现与工具调用 · 约 35 分钟

::: tip 一句话记住这一章
第 02 章只搭好了“送信管道”（Stdio / HTTP），管道里传的是什么信件还没规定。  
**这一章给管道装上了“共同语言”（JSON-RPC 2.0）和“业务大脑”：**
1. **`jsonrpc.py`**：用 Pydantic 校验收到的 JSON 是不是合法的 JSON-RPC 2.0 报文；
2. **`messages/`**：按 `method` 分发处理 MCP 的 4 个核心指令（`initialize`、`ping`、`tools/list`、`tools/call`）；
3. **`tools/`**：手写 `@tool` 装饰器，自动把普通 Python 函数变成带 `inputSchema` 与参数校验的 MCP 工具！
:::

---

## 1. 一张图看懂完整请求链路

不管请求是从 **Stdio** 还是 **HTTP** 进来，背后的处理流程完全一模一样：

```text
客户端发来一行 JSON（经 Stdio 或 POST /mcp）
  {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
   "params": {"name": "get_character", "arguments": {"name": "钟离"}}}
                    │
                    ▼
  ┌────────────────────────────────────────────────────────┐
  │ 1. 协议解析层 (jsonrpc.py)                              │
  │    jsonrpc_message_adapter.validate_json(raw)          │
  │    区分：Request(有id，要回) vs Notification(无id，不回)  │
  └─────────────────────────┬──────────────────────────────┘
                            │ 仅 Request 继续往下走
                            ▼
  ┌────────────────────────────────────────────────────────┐
  │ 2. 消息分发工厂 (messages/__init__.py)                  │
  │    按 method 查 MESSAGES 字典：                         │
  │    • "initialize" → Initialize.reply()  (握手报能力)    │
  │    • "ping"       → Ping.reply()        (心跳检测)      │
  │    • "tools/list" → ToolsList.reply()   (列出所有工具)  │
  │    • "tools/call" → ToolsCall.reply()   (执行具体工具)  │
  └─────────────────────────┬──────────────────────────────┘
                            │ 如果是 tools/call
                            ▼
  ┌────────────────────────────────────────────────────────┐
  │ 3. 工具工厂与装饰器 (tools/)                             │
  │    create_tool("get_character") → 拿到 Tool(fn) 实例    │
  │    tool(arguments) → 触发 __call__：                    │
  │      ① Pydantic 自动校验参数类型                         │
  │      ② 调用真正的 Python 函数 get_character(name="钟离") │
  └─────────────────────────┬──────────────────────────────┘
                            │ 打包成 JSONRPCResponse
                            ▼
  {"jsonrpc": "2.0", "id": 3,
   "result": {"content": [{"type": "text", "text": "[]"}], "isError": false}}
```

---

## 2. 模块一：JSON-RPC 2.0 到底是什么？（`jsonrpc.py`）

很多初学者听到 **JSON-RPC 2.0** 觉得很吓人，其实它就是一套**极简的远程函数调用 JSON 约定**，总共只有 **4 种消息格式**：

| 报文类型 | 类名 | 必选字段 | 服务端怎么处理？ |
| :--- | :--- | :--- | :--- |
| **请求 (Request)** | `JSONRPCRequest` | `jsonrpc: "2.0"`, **`id`**, `method`, (`params`) | **必须回复**（带上相同的 `id`） |
| **通知 (Notification)** | `JSONRPCNotification` | `jsonrpc: "2.0"`, `method`, (`params`) —— **没有 `id`** | **不需要回复**（Stdio 直接 `continue`；HTTP 返回 `202 Accepted`） |
| **成功响应 (Response)** | `JSONRPCResponse` | `jsonrpc: "2.0"`, `id`, `result` | 服务端返回给客户端 |
| **错误响应 (Error)** | `JSONRPCError` | `jsonrpc: "2.0"`, `id`, `error: {code, message}` | 方法不存在 (`-32601`) 或参数非法 (`-32602`) 时返回 |

### 代码里的 3 个精妙细节
1. **`extra="forbid"`**：Pydantic 严格禁止多余字段，保证 `JSONRPCRequest` 和 `JSONRPCNotification` 不会互相误匹配。
2. **`RequestId = Annotated[int, Field(strict=True)] | str`**：为什么要加 `strict=True`？因为在 Python 里 `bool` 是 `int` 的子类，不加 `strict=True` 的话，`id: true` 也会被当成 `1` 蒙混过关！
3. **`TypeAdapter(JSONRPCMessage)`**：一行 `jsonrpc_message_adapter.validate_json(line)` 就能自动判断这条 JSON 属于 4 种类型里的哪一种，并反序列化成对应的强类型对象。

---

## 3. 模块二：MCP 的 4 个核心消息（`messages/`）

和第 02 章的 `transports/` 一模一样，`messages/` 也采用了**抽象基类 `Message` + 工厂字典 `MESSAGES`** 的设计：

```python
MESSAGES: dict[str, type[Message]] = {
    "initialize": Initialize,
    "ping": Ping,
    "tools/list": ToolsList,
    "tools/call": ToolsCall,
}
```

当一个 AI 客户端（比如 Cursor）刚连上你的 MCP Server 时，它们会按这个顺序“对话”：

1. **`initialize`（握手）**：客户端问“你是谁、支持哪些能力？”  
   服务端回 `protocolVersion`（如 `"2025-11-25"`）、`serverInfo` 以及 `capabilities: {"tools": {}}`（告诉对方“我提供工具能力”）。
2. **`notifications/initialized`（就绪通知）**：客户端发一条**没有 `id` 的通知**说“我准备好了”。  
   因为它是 `JSONRPCNotification`，不是 `JSONRPCRequest`，服务端静默收下（Stdio 跳过、HTTP 回 `202`）。
3. **`tools/list`（工具发现）**：客户端问“你都有哪些工具？每个工具要传什么参数？”  
   服务端遍历 `TOOLS` 字典，把每个工具的 `name`、`description`、`inputSchema` 全部返回，大模型就是靠这份清单决定怎么调用工具的！
4. **`tools/call`（执行工具）**：大模型决定调用某个工具后，客户端发来 `{"name": "get_character", "arguments": {"name": "钟离"}}`。  
   服务端找到工具执行后，按 MCP 规范包装成 `{"content": [{"type": "text", "text": "..."}], "isError": false}` 返回。
5. **`ping`（心跳保活）**：随时检测服务还活着没，服务端直接回 `{}`。

---

## 4. 模块三：手写 `@tool` 装饰器的魔法（`tools/base.py`）

这是全章最酷的部分！你平时用 LangChain 或 FastMCP 时，只要在函数上面写一个 `@tool`，框架就自动知道函数的参数说明和 JSON Schema。**这一章用不到 50 行代码揭开了它的底层原理：**

先看怎么定义一个工具（`tools/get_character.py`）：
```python
@tool
def get_character(name: Annotated[str, Field(description="角色的中文名")]) -> list:
    """查角色的星级、元素、武器类型"""
    return []
```

写上 `@tool` 后，Python 底层依次做了这 **4 件事**：

1. **包装成 `Tool` 实例**：`def tool(fn) -> Tool: return Tool(fn)`，原本的普通函数被包成了一个 `Tool` 对象。
2. **反射提取函数签名（`model_of(fn)`）**：
   - 用 `get_type_hints(fn, include_extras=True)` 拿到参数类型和 `Field(description=...)` 描述；
   - 用 `inspect.signature(fn)` 拿到参数名和默认值（没有默认值的标记为 `...` 必填）；
   - 用 Pydantic 的 `create_model(fn.__name__, **fields)` **在运行时动态捏出一个 Pydantic 模型类**！
3. **自动生成 `inputSchema`（`definition()`）**：
   - 函数名 `fn.__name__` → `name`
   - 函数文档字符串 `inspect.getdoc(fn)` → `description`
   - 动态模型的 `self.model.model_json_schema()` → 标准 JSON Schema（`inputSchema`）！
4. **用 `__call__` 拦截调用并做参数校验**：
   - 当 `ToolsCall` 执行 `tool(arguments)` 时，会自动触发 `Tool.__call__`；
   - 先过一遍 `data = self.model.model_validate(arguments)` 校验参数合法性，再执行真正的 `self.fn(**data.model_dump())`。

---

## 5. 本地动手测试完整 MCP 握手与调用

### 方式 A：通过 Stdio 一口气跑完「握手 → 查工具列表 → 调工具」

```bash
cd agent/03-jsonrpc/server
cat <<'EOF' | uv run main.py --transport stdio
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_character","arguments":{"name":"钟离"}}}
{"jsonrpc":"2.0","id":4,"method":"unknown/method"}
EOF
```

你会在终端里直接看到 4 条标准 JSON-RPC 2.0 回复（注意第 2 条通知没有回复，第 5 条返回了 `-32601 Method not found` 错误码）：

```json
{"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-11-25","capabilities":{"tools":{}},"serverInfo":{"name":"mini-sql-mcp","version":"0.1.0"}}}
{"jsonrpc":"2.0","id":2,"result":{"tools":[...]}}
{"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"[]"}],"isError":false}}
{"jsonrpc":"2.0","id":4,"error":{"code":-32601,"message":"Method not found: unknown/method"}}
```

### 方式 B：通过 HTTP 模式测试

终端 1 启动服务：
```bash
cd agent/03-jsonrpc/server
uv run main.py --transport http --port 8000
```

终端 2 用 `curl` 调用 `tools/list`：
```bash
curl -s -X POST http://127.0.0.1:8000/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

---

## 6. 核心源码参考

### 协议模型与错误定义 `agent/03-jsonrpc/server/jsonrpc.py`

<<< @/../agent/03-jsonrpc/server/jsonrpc.py

### 消息分发工厂 `agent/03-jsonrpc/server/messages/__init__.py`

<<< @/../agent/03-jsonrpc/server/messages/__init__.py

### 工具调用消息处理 `agent/03-jsonrpc/server/messages/tools_call.py`

<<< @/../agent/03-jsonrpc/server/messages/tools_call.py

### 手写 `@tool` 装饰器核心 `agent/03-jsonrpc/server/tools/base.py`

<<< @/../agent/03-jsonrpc/server/tools/base.py

### 工具定义示例 `agent/03-jsonrpc/server/tools/get_character.py`

<<< @/../agent/03-jsonrpc/server/tools/get_character.py

### Stdio 传输层接入协议 `agent/03-jsonrpc/server/transports/stdio.py`

<<< @/../agent/03-jsonrpc/server/transports/stdio.py

### HTTP 传输层接入协议 `agent/03-jsonrpc/server/transports/http.py`

<<< @/../agent/03-jsonrpc/server/transports/http.py

---

## 7. 初学者常见问题 & 自测清单

::: warning 值得注意的工程细节
1. **为什么 `main.py` 里把 `setup_logging()` 提到了 `from transports import ...` 之前？**  
   因为导入 `transports` → `messages` → `tools` 时，`@tool` 装饰器在模块导入阶段就会立即运行 `model_of(fn)` 并打印日志！如果等 `main()` 里才初始化日志，导入阶段的日志就会丢失。
2. **Stdio 写完消息为什么要加 `sys.stdout.flush()`？**  
   Python 对管道输出默认是有缓冲区的。如果不手动 `flush()`，回复可能一直卡在缓冲区里没发出去，父进程（AI 客户端）就会一直干等直到超时！
3. **为什么这里 3 个模块（`transports/`、`messages/`、`tools/`）都用“字典 + `create_xxx`”？**  
   这就是一套非常干净的“**注册表 + 工厂**”风格：结构统一、读起来毫无心智负担，新增传输层、新增协议方法、新增工具全都是同一个套路。
:::

**学完自测**：
- [ ] `JSONRPCRequest` 和 `JSONRPCNotification` 最大的区别是什么？HTTP 收到 Notification 应该返回什么状态码？
- [ ] MCP 客户端刚连上服务端时，通常会依次发送哪几个 `method`？
- [ ] `@tool` 装饰器是如何不写任何手写 JSON，就自动生成给大模型看的 `inputSchema` 的？
- [ ] 为什么在 `StdioTransport.send()` 里写完 `stdout` 后必须调用 `sys.stdout.flush()`？
