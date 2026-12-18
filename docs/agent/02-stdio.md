---
title: "02 手写 Stdio 与双传输层架构"
description: "初学者友好的 MCP Stdio 传输层学习笔记：搞懂父子进程 stdin/stdout 通信、为什么日志不能写 stdout，以及如何用抽象基类与工厂模式统一 stdio 和 http"
outline: [2, 3]
---

# 第 02 章：手写 Stdio 与双传输层架构

> **学习参考源码**：[coder-thor/mini-sql-mcp (`02-stdio`)](https://github.com/coder-thor/mini-sql-mcp/releases/tag/02-stdio)  
> **本地代码目录**：`agent/02-stdio/`（重点在 `server/`，可直接运行）  
> **难度定位**：初学者友好 · 理解 MCP 本地进程通信与工程解耦 · 约 20 分钟

::: tip 一句话记住这一章
**MCP 主要有两种传输方式：远程用 Streamable HTTP，本地用 Stdio。**  
Stdio 模式最核心的特征是：**服务端自己不需要开端口，它等着 AI 客户端（如 Cursor、Claude Desktop）作为父进程把它拉起来，然后通过 `stdin` 收消息、`stdout` 回消息。**  
同时，为了避免在 `main.py` 里写一堆 `if / elif`，这一章用**抽象基类 + 工厂模式**把 `stdio` 和 `http` 优雅拆开了。
:::

---

## 1. Stdio vs Streamable HTTP：什么时候用哪一个？

在第 01 章我们学了 Streamable HTTP，那为什么 MCP 还要有 Stdio（标准输入/输出）？

| 维度 | Stdio（标准输入输出） | Streamable HTTP |
| :--- | :--- | :--- |
| **谁来启动服务端？** | **AI 客户端（父进程）自动拉起**，例如 Cursor 背后执行 `uv run main.py` | 开发者或运维提前启动，监听 `host:port`（如 `127.0.0.1:8000`） |
| **怎么传数据？** | 父子进程之间的内存管道：`stdin`（收）和 `stdout`（发） | 网络请求：`POST /mcp`（支持 JSON 与 SSE） |
| **典型场景** | 本地工具（读本地文件、查本地 SQLite、跑本地命令），**零网络配置、开箱即用** | 远程团队共享服务、云端部署、多客户端并发连接 |
| **最大避坑点** | **`stdout` 被协议独占！绝对不能随便 `print()` 打日志** | 需要处理网络超时、反向代理缓冲与鉴权 |

---

## 2. 核心架构图（双传输层 + 工厂模式）

这一章开始，代码从“单文件脚本”进化为“可扩展的工程骨架”：

```text
命令行启动: uv run main.py --transport stdio (或 http)
                  │
                  ▼
        ┌───────────────────┐
        │      main.py      │  1. 解析 CLI 参数 (--transport / --host / --port)
        │   setup_logging() │  2. 把所有日志重定向到 log.txt（保护 stdout！）
        └─────────┬─────────┘
                  │ create_transport(name, options)
                  ▼
        ┌───────────────────┐
        │   TRANSPORTS 字典  │  工厂映射：
        │  "stdio" → Stdio  │  以后新增传输方式，只需加新类+注册一行，
        │  "http"  → Http   │  不用改 main.py！（开闭原则）
        └────┬─────────┬────┘
             │         │
             ▼         ▼
    ┌────────────┐  ┌────────────┐
    │   Stdio    │  │    Http    │  都继承自抽象基类 Transport(ABC)
    │  .serve()  │  │  .serve()  │  必须实现统一的 .serve() 方法
    │ 读 stdin   │  │ 起 FastAPI │
    └────────────┘  └────────────┘
```

### Stdio 模式下，父子进程怎么对话？

```text
AI 客户端（父进程，如 Cursor / 你的终端）
   │                                       ▲
   │ 写入一行 JSON 到子进程 stdin           │ 从子进程 stdout 读取返回
   ▼                                       │
┌───────────────────────────────────────────────┐
│  MCP Server 子进程 (uv run main.py)           │
│                                               │
│  for line in sys.stdin:                       │
│      logger.info("recv %s", line)  ──▶ log.txt│  ◀── 日志必须写文件/stderr，
│                                               │      绝对不能 print() 到 stdout！
└───────────────────────────────────────────────┘
```

---

## 3. 初学者必懂的 3 个关键设计

### ① 为什么 `logger.py` 要把日志写进 `log.txt`？
这是写 Stdio MCP Server **99% 的初学者都会踩的第一个大坑**！

在 Stdio 模式下，AI 客户端把你程序的 `stdout`（标准输出）当成**纯 JSON 协议通道**。如果你在代码里顺手写了一句：
```python
print("服务启动成功！")  # ❌ 灾难！客户端会尝试把这句中文当 JSON 解析，直接报错断开！
```
所以 `logger.py` 专门把 Python 的 `logging` 输出重定向到文件 `server/log.txt`（实际工程里也可以输出到 `sys.stderr`），彻底保证 `stdout` 干干净净只吐协议消息。

### ② 为什么要用 `ABC` 抽象基类（`transports/base.py`）？
代码里定义了：
```python
class Transport(ABC):
    def __init__(self, options: TransportOptions) -> None:
        self.options = options

    @abstractmethod
    def serve(self) -> None: ...
```
给初学者的通俗理解：**`Transport` 就像一份“上岗合同”**——不管以后你写的是 `StdioTransport`、`HttpTransport` 还是别的什么传输方式，只要签了这份合同（继承 `Transport`），就**必须**实现 `serve()` 方法，否则 Python 直接拒绝实例化。

这样 `main.py` 就完全不需要关心底层是谁，只管无脑调用 `.serve()` 就行！

### ③ 为什么用字典做“工厂模式”（`transports/__init__.py`）？
对比一下两种写法：

- **新手写法（耦合重）**：在 `main.py` 里写 `if transport == "stdio": ... elif transport == "http": ...`。每次加一种新传输方式，都得去翻 `main.py` 改代码。
- **工厂字典写法（开闭原则）**：
  ```python
  TRANSPORTS: dict[str, type[Transport]] = {
      "stdio": StdioTransport,
      "http": HttpTransport,
  }

  def create_transport(name: str, options: TransportOptions) -> Transport:
      return TRANSPORTS[name](options)
  ```
  `main.py` 一行都不用改，后续扩展只要新增一个子类并在 `TRANSPORTS` 字典里登记即可。

---

## 4. 源码拆解与完整代码

这一章的服务端还是“**抓包观察版**”——它先把 `stdio` 收到的每一行输入、以及 `http` 收到的请求头和请求体原样记录到 `log.txt`，帮你先亲眼看清 AI 客户端（比如 Cursor）连上来时到底发了什么数据；真正解析并回复这些 JSON-RPC 消息会在第 03 章完成。

### 入口文件 `agent/02-stdio/server/main.py`

<<< @/../agent/02-stdio/server/main.py

### 日志隔离 `agent/02-stdio/server/logger.py`

<<< @/../agent/02-stdio/server/logger.py

### 传输层抽象基类 `agent/02-stdio/server/transports/base.py`

<<< @/../agent/02-stdio/server/transports/base.py

### 传输层工厂 `agent/02-stdio/server/transports/__init__.py`

<<< @/../agent/02-stdio/server/transports/__init__.py

### Stdio 传输实现 `agent/02-stdio/server/transports/stdio.py`

<<< @/../agent/02-stdio/server/transports/stdio.py

### HTTP 传输实现 `agent/02-stdio/server/transports/http.py`

<<< @/../agent/02-stdio/server/transports/http.py

---

## 5. 本地动手体验

### 实验 1：手动模拟父进程向 Stdio 服务端发消息

```bash
cd agent/02-stdio/server
printf '{"hello":"mcp"}\n{"step":2}\n' | uv run main.py --transport stdio
```

你会发现终端里**没有任何输出**（因为 `stdout` 保持干净，日志都进了文件）。接着查看日志：

```bash
cat log.txt
```

你会看到类似记录：
```text
2026-xx-xx INFO [stdio pid=12345] started argv=['main.py', '--transport', 'stdio']
2026-xx-xx INFO [stdio pid=12345] recv {"hello":"mcp"}
2026-xx-xx INFO [stdio pid=12345] recv {"step":2}
2026-xx-xx INFO [stdio pid=12345] stdin closed, exiting
```

### 实验 2：切换到 HTTP 模式观察日志

```bash
cd agent/02-stdio/server
uv run main.py --transport http --port 8000
```

在另一个终端用 `curl` 发一条测试请求（发完后按 `Ctrl+C` 模拟客户端断开）：

```bash
curl -X POST http://127.0.0.1:8000/mcp \
  -H "Content-Type: application/json" \
  -d '{"method":"ping"}'
```

再查看 `log.txt`，就能看到完整的请求头、请求体以及 `client disconnected` 日志！

---

## 6. 初学者常见疑问 & 自测清单

::: warning 避坑提示
1. **为什么 `uv run main.py` 执行后光标一直闪、像“卡死”一样？**  
   这是正常的！`--transport` 默认是 `stdio`，程序正在 `for line in sys.stdin:` 阻塞等待父进程往 `stdin` 写数据。输入任意一行回车它就会记到 `log.txt`，按 `Ctrl+D`（EOF）关闭输入流后程序会自动退出。
2. **为什么 `uvicorn.run(..., log_config=None)` 要传 `log_config=None`？**  
   防止 Uvicorn 用自己的默认日志配置把我们 `setup_logging()` 配置好的文件日志冲掉。
:::

**学完自测**：
- [ ] 能说清 Stdio 和 Streamable HTTP 在“谁启动进程”和“走什么通道”上的区别。
- [ ] 明白为什么在 Stdio MCP Server 里绝对不能随意 `print()`，以及 `logger.py` 是如何解决这个问题的。
- [ ] 理解 `Transport(ABC)` + `TRANSPORTS` 工厂字典是如何让 `main.py` 做到“新增传输方式不用改入口代码”的。

👉 传输层通道已经打通，接下来进入 **[第 03 章：手写 JSON-RPC 2.0 与完整 MCP 协议栈](/agent/03-jsonrpc)**，让服务端真正听懂并回复 AI 客户端！
