"""
为 27 节 LangChain 课程提供结构化的学习导读、执行脉络、核心 API、踩坑指南、自测清单与课后挑战。
被 scripts/generate_site.py 自动引用，确保每次 npm run sync 都能生成高质量学习页面。
"""

from __future__ import annotations

LESSON_GUIDES: dict[int, dict] = {
    1: {
        "difficulty": "入门",
        "duration": "约 25 分钟",
        "prerequisite": "环境配置与 .env 准备",
        "prerequisite_link": "/guide/getting-started",
        "apis": ["init_chat_model", "create_agent", "@tool", "HumanMessage", "CallbackHandler"],
        "overview": (
            "本课是你进入 LangChain 生态的第一步。与其直接背概念，我们用 5 个递进式 Demo "
            "带你从零跑通一个最小可用 Agent：先让大模型直接回答问题，再给它接上外部工具（查天气、计算器），"
            "最后理解消息列表如何构成多轮上下文，并接入 Langfuse 看到每一次模型调用的完整链路。"
        ),
        "flow": (
            "用户输入 (HumanMessage)\n"
            "      │\n"
            "      ▼\n"
            "┌──────────────┐   需要外部信息？   ┌───────────────────┐\n"
            "│  LLM 大模型   │ ───────────────▶ │ @tool 工具函数执行 │\n"
            "│ (决策与推理)  │ ◀─────────────── │ (返回 ToolMessage) │\n"
            "└──────────────┘   拿到工具结果后   └───────────────────┘\n"
            "      │ 信息充足\n"
            "      ▼\n"
            "最终回答 (AIMessage)"
        ),
        "pitfalls": [
            "运行报错 `AuthenticationError` 或连接超时：请先确认仓库根目录已创建 `.env` 文件，且 `OPENAI_API_KEY` 与 `OPENAI_API_BASE` 已正确填写。",
            "Agent 没有调用你写的工具：大模型完全依赖 `@tool` 函数的 **docstring 描述和参数类型注解** 来判断是否调用，描述越清晰，命中率越高。",
            "没配置 Langfuse 也能跑吗？可以。Langfuse 属于可选可观测性回调，不配置环境变量不会影响核心 Agent 运行。",
        ],
        "checklist": [
            "已成功在本地运行 `demos/lesson01/example_1.py` 并看到 Agent 正常输出",
            "理解 `init_chat_model` 与 `create_agent` 各自负责的职责",
            "明白为什么定义 `@tool` 时必须写清楚函数文档字符串和参数类型",
            "能够区分 `SystemMessage`、`HumanMessage` 和 `AIMessage` 的作用",
        ],
        "challenge": "在 `demos/lesson01/example_3.py` 中新增一个 `get_current_time` 工具，让 Agent 回答“现在几点了？顺便帮我算一下 23 * 47”，观察它是否自动连续调用两个工具。",
    },
    2: {
        "difficulty": "入门",
        "duration": "约 30 分钟",
        "prerequisite": "L01 环境搭建与快速入门",
        "prerequisite_link": "/lessons/lesson01",
        "apis": ["init_chat_model", "with_structured_output", "bind_tools", "BaseModel", "stream"],
        "overview": (
            "在真实工程中，大模型不仅要“会聊天”，更要能稳定输出 JSON 结构给下游代码消费。本课深入拆解 "
            "Chat Model 的底层消息协议、流式输出（Streaming）、基于 Pydantic 的结构化输出，以及模型原生 Tool Calling 机制。"
        ),
        "flow": (
            "[SystemMessage, HumanMessage, ...]\n"
            "               │\n"
            "               ▼\n"
            "     ChatModel.invoke / stream\n"
            "      ├── 普通文本 ──▶ AIMessage.content\n"
            "      ├── with_structured_output(Schema) ──▶ Pydantic 对象\n"
            "      └── bind_tools([fn]) ──▶ AIMessage.tool_calls"
        ),
        "pitfalls": [
            "使用 `with_structured_output` 时，务必给 Pydantic 字段写明 `Field(description=...)`，否则模型容易填错字段语义或格式。",
            "`bind_tools` 只是把工具声明发给模型，模型返回的 `tool_calls` 只是“调用意图”，并不会自动执行函数（自动执行循环由 Agent 负责）。",
            "不同模型厂商对 `temperature`、流式 tool_calls 的支持略有差异，切换模型时建议先跑一遍最小 Demo 验证。",
        ],
        "checklist": [
            "能够用 Pydantic `BaseModel` 约束模型输出严格的业务数据结构",
            "理解 `bind_tools` 与 `create_agent` 的区别：一个是单次决策，一个是循环执行",
            "掌握 `stream()` 流式输出并能实时打印 token 片段",
        ],
        "challenge": "改造结构化输出示例，定义一个 `BookReview(title, rating, pros, cons)` 模型，让 LLM 分析一段书评并返回强类型 Python 对象。",
    },
    3: {
        "difficulty": "入门",
        "duration": "约 30 分钟",
        "prerequisite": "L02 模型与消息",
        "prerequisite_link": "/lessons/lesson02",
        "apis": ["@tool", "StructuredTool", "args_schema", "InjectedState", "handle_tool_error"],
        "overview": (
            "工具（Tool）是 Agent 触达外部世界的双手。本课超越最基础的 `@tool` 装饰器，重点解决工程落地中最常见的难题："
            "复杂多参数校验、工具执行抛异常时如何优雅降级而不崩掉整个 Agent、以及如何将工具输出流式反馈给用户。"
        ),
        "flow": (
            "LLM 生成 tool_calls 参数\n"
            "      │\n"
            "      ▼\n"
            "Pydantic args_schema 参数校验\n"
            "      │\n"
            "      ▼\n"
            "执行工具函数 ──(异常)──▶ 返回可读错误提示给 LLM 自我修正\n"
            "      │ (成功)\n"
            "      ▼\n"
            "返回 ToolMessage 驱动下一轮推理"
        ),
        "pitfalls": [
            "工具函数直接抛出未捕获异常会导致 Agent 中断；生产环境建议捕获业务异常并返回清晰的中文/英文错误说明，让模型有机会换参数重试。",
            "不要把敏感凭据（如数据库密码、用户 Token）作为模型可填写的普通参数，应通过运行时上下文或注入机制传入。",
        ],
        "checklist": [
            "能使用 `args_schema` 为多参数工具编写严格的输入校验规则",
            "理解工具错误处理机制，能让模型根据错误反馈自动重试",
            "掌握同步工具与异步/流式工具的适用场景",
        ],
        "challenge": "给一个自定义工具加上故意触发的除零/参数越界错误，对比“直接抛异常”与“返回友好错误提示”两种情况下 Agent 的最终表现。",
    },
    4: {
        "difficulty": "入门",
        "duration": "约 35 分钟",
        "prerequisite": "L03 工具高级用法",
        "prerequisite_link": "/lessons/lesson03",
        "apis": ["ChatPromptTemplate", "dynamic_prompt", "before_model", "after_model", "wrap_tool_call"],
        "overview": (
            "当系统越来越复杂，硬编码一段 System Prompt 很快会失控。本课介绍动态提示词模板与 LangChain 中间件（Middleware）机制，"
            "让你能够在模型调用前后、工具执行前后插入统一逻辑（如权限校验、敏感词过滤、日志审计、动态切换人设或模型）。"
        ),
        "flow": (
            "输入请求 ─▶ [before_model 钩子] ─▶ LLM 调用 ─▶ [after_model 钩子]\n"
            "                                       │\n"
            "                                 [wrap_tool_call 拦截]\n"
            "                                       ▼\n"
            "                                   工具执行与审计"
        ),
        "pitfalls": [
            "多个 Middleware 同时挂载时，执行顺序与注册顺序强相关：前置钩子正序执行，后置钩子通常逆序包回。",
            "动态提示词里尽量避免塞入过长且无结构的原始数据，否则会迅速挤占上下文窗口并稀释核心指令权重。",
        ],
        "checklist": [
            "能根据用户角色或运行时状态动态生成 System Prompt",
            "理解 Middleware 的洋葱模型与 `before_model` / `after_model` 的触发时机",
            "知道如何用中间件做统一的日志记录、限流或内容合规审查",
        ],
        "challenge": "编写一个自定义 Middleware：在每次调用模型前打印当前消息条数，并在模型返回后统计耗时（毫秒）。",
    },
    5: {
        "difficulty": "实战",
        "duration": "约 30 分钟",
        "prerequisite": "L04 提示词与中间件",
        "prerequisite_link": "/lessons/lesson04",
        "apis": ["create_agent", "ReAct", "response_format", "AgentState"],
        "overview": (
            "正式进入 LangChain 核心应用阶段！本课系统剖析 Agent 的核心工作循环——ReAct（Reason + Act），"
            "带你理解 Agent 如何自主拆解任务、决定何时调用工具、何时停止循环，以及如何在 Agent 中管理结构化输出与自定义状态。"
        ),
        "flow": (
            "Thought (推理下一步) ─▶ Action (调用工具) ─▶ Observation (观察结果)\n"
            "        ▲                                              │\n"
            "        └──────────── 信息不足？继续下一轮循环 ──────────┘\n"
            "                               │ 达成目标\n"
            "                               ▼\n"
            "                        Final Answer"
        ),
        "pitfalls": [
            "Agent 陷入死循环反复调用同一个工具：通常是工具返回信息太模糊或系统提示词缺少“何时停止”的明确约束，建议设置 `recursion_limit`。",
            "简单确定性流程（固定 A -> B -> C）不要硬上 Agent，直接写普通链或代码更稳定、更省 Token。",
        ],
        "checklist": [
            "能用自己的话解释 ReAct 循环的三个关键步骤",
            "掌握 `create_agent` 的核心参数（model、tools、system_prompt、response_format）",
            "知道如何通过自定义状态字段在 Agent 执行过程中传递业务信息",
        ],
        "challenge": "为本课的 Agent 设置一个清晰的 `response_format` 结构，要求它在完成多步工具查询后，同时输出“结论”和“参考来源列表”。",
    },
    6: {
        "difficulty": "实战",
        "duration": "约 40 分钟",
        "prerequisite": "L05 Agent 基础",
        "prerequisite_link": "/lessons/lesson05",
        "apis": ["Document", "RecursiveCharacterTextSplitter", "OpenAIEmbeddings", "InMemoryVectorStore", "create_agent"],
        "overview": (
            "RAG（检索增强生成）是企业落地大模型最核心的架构模式，用来解决“模型不知道私有知识”和“胡说八道（幻觉）”两大痛点。"
            "本课完整打通离线索引（加载 -> 切分 -> 向量化 -> 入库）与在线检索生成（语义召回 -> RAG Agent 问答）全链路。"
        ),
        "flow": (
            "【离线索引】原始文档 ─▶ 文本切分(Chunk) ─▶ Embedding 向量化 ─▶ 向量库\n"
            "                                                                │\n"
            "【在线问答】用户提问 ─▶ 问题向量化 ─▶ Top-K 相似度检索 ◀─────────┘\n"
            "                                          │\n"
            "                                          ▼\n"
            "                           拼接参考片段 + Prompt ─▶ LLM 生成有据回答"
        ),
        "pitfalls": [
            "`chunk_size` 太大容易引入噪声，太小容易截断上下文；中文技术文档一般从 `500~800` 字符 + `100` overlap 起步调优。",
            "Embedding 模型必须与检索时保持完全一致，更换 Embedding 模型后需要重新构建向量索引。",
            "如果检索召回不到内容，先单独打印 `similarity_search` 的结果排查切分和相似度，再调 Prompt。",
        ],
        "checklist": [
            "能清晰区分 RAG 的“离线索引阶段”与“在线检索阶段”",
            "理解 `chunk_size` 与 `chunk_overlap` 对检索质量的影响",
            "掌握如何将向量检索封装成 Tool，让 Agent 按需触发 RAG 检索",
        ],
        "challenge": "替换示例中的文档为你自己的 Markdown 笔记，调整 `k=2` 与 `k=5` 对比回答的准确度与 Token 消耗差异。",
    },
    7: {
        "difficulty": "实战",
        "duration": "约 35 分钟",
        "prerequisite": "L05 Agent 基础",
        "prerequisite_link": "/lessons/lesson05",
        "apis": ["SQLDatabase", "SQLDatabaseToolkit", "create_agent", "HumanInTheLoopMiddleware"],
        "overview": (
            "相比 RAG 处理非结构化文档，SQL Agent 让大模型直接与结构化业务数据库对话（Text-to-SQL）。"
            "本课带你连接数据库、让 Agent 自动查看表结构（Schema）、编写并校验 SQL、以及在执行敏感操作前加入人类审核（HITL）。"
        ),
        "flow": (
            "自然语言提问 ─▶ 查看表清单 (list_tables) ─▶ 获取表结构 (get_schema)\n"
            "                                                    │\n"
            "      结果汇总 ◀─ 执行查询 (query_sql) ◀─ [安全校验 / 人工审核] ◀─ 生成 SQL"
        ),
        "pitfalls": [
            "永远不要给 SQL Agent 直接分配生产库的写权限账号！务必使用 **只读账号（READ ONLY）** 并限制单次查询返回行数（如 `LIMIT 20`）。",
            "表名/列名缺乏注释时，大模型很容易猜错字段含义；给关键表补充表注释或 Few-shot SQL 示例能大幅提升准确率。",
        ],
        "checklist": [
            "理解 SQL Agent 为什么必须先查表结构（Schema）再生成 SQL",
            "掌握 `SQLDatabase` 和 `SQLDatabaseToolkit` 的基本用法",
            "了解 SQL 注入防护、只读权限隔离和人工介入审批的重要性",
        ],
        "challenge": "在 System Prompt 中增加一条规则：“所有查询必须附带 `LIMIT 5`，且禁止使用 `SELECT *`”，测试 Agent 是否严格遵守。",
    },
    8: {
        "difficulty": "实战",
        "duration": "约 40 分钟",
        "prerequisite": "L04 提示词与中间件",
        "prerequisite_link": "/lessons/lesson04",
        "apis": ["Runtime", "context_schema", "ToolRuntime", "InMemoryStore", "State"],
        "overview": (
            "Context Engineering（上下文工程）是决定复杂 Agent 成败的关键能力：在恰当的时机，把恰当的信息精准喂给模型。"
            "本课系统梳理三类上下文：不可变的静态运行时上下文、随轮次变化的动态 State，以及跨会话持久化的 Store。"
        ),
        "flow": (
            "┌─ 静态上下文 (Runtime Context)：user_id / 租户配置 / 权限（单次运行不变）\n"
            "├─ 动态状态 (Agent State)：对话消息 / 中间变量（随节点推进更新）\n"
            "└─ 持久存储 (Store)：用户画像 / 历史偏好（跨线程长期保留）"
        ),
        "pitfalls": [
            "不要把所有数据都塞进 State：State 会随 Checkpointer 序列化持久化，数据库连接、不可序列化对象应放在 Runtime Context 中。",
            "在工具函数里读取上下文时，注意区分普通模型入参和运行时注入参数，避免把内部 ID 暴露给模型瞎编。",
        ],
        "checklist": [
            "能区分静态上下文（Context）、动态状态（State）与长期存储（Store）的生命周期",
            "掌握通过 `context_schema` 传递租户/用户身份信息给 Prompt 和 Tool",
            "理解上下文裁剪与按需注入对降低 Token 成本的作用",
        ],
        "challenge": "为同一个 Agent 分别传入“新手用户”和“资深工程师”两种 Runtime Context，验证它是否自动切换回复深度和可用工具。",
    },
    9: {
        "difficulty": "进阶",
        "duration": "约 30 分钟",
        "prerequisite": "L05 Agent 基础",
        "prerequisite_link": "/lessons/lesson05",
        "apis": ["InMemorySaver", "SqliteSaver", "thread_id", "trim_messages", "RemoveMessage"],
        "overview": (
            "没有记忆的 Agent 每句话都是“初次见面”。本课聚焦线程级（Thread-scoped）短期记忆："
            "如何借助 Checkpointer 按 `thread_id` 自动保存多轮对话，以及当对话超过上下文窗口时如何通过裁剪（Trim）或摘要（Summarize）优雅瘦身。"
        ),
        "flow": (
            "第 1 轮 (thread_id='u1') ─▶ Checkpointer 保存状态快照\n"
            "                                      │\n"
            "第 2 轮 (thread_id='u1') ─▶ 自动恢复历史 ─▶ [超长裁剪/摘要] ─▶ LLM 推理"
        ),
        "pitfalls": [
            "调用时忘记传 `config={'configurable': {'thread_id': '...'}}`，会导致 Checkpointer 无法关联历史对话。",
            "裁剪历史消息时，千万不能把成对的 `AIMessage(tool_calls)` 和 `ToolMessage` 拆散，否则多数模型 API 会直接报 400 参数错误。",
        ],
        "checklist": [
            "理解 `thread_id` 在多用户并发会话隔离中的核心作用",
            "掌握 `InMemorySaver` 与数据库持久化 Checkpointer 的切换方式",
            "知道如何处理超长对话历史（裁剪、删除或生成摘要）",
        ],
        "challenge": "使用两个不同的 `thread_id` 同时与同一个 Agent 对话，验证两个会话的记忆完全隔离互不串味。",
    },
    10: {
        "difficulty": "进阶",
        "duration": "约 35 分钟",
        "prerequisite": "L09 短期记忆",
        "prerequisite_link": "/lessons/lesson09",
        "apis": ["InMemoryStore", "namespace", "put", "search", "Semantic Memory"],
        "overview": (
            "短期记忆只在单次会话有效，而长期记忆能让 Agent 跨天、跨会话记住用户的偏好、身份与历史经验。"
            "本课基于 LangGraph Store，深入讲解语义记忆、情景记忆、程序性记忆以及 Profile（单一画像）vs Collection（集合条目）两种建模方式。"
        ),
        "flow": (
            "会话 A：用户说“我喜欢用 Python 且偏好简洁回复”\n"
            "      │  提取长期记忆并写入 Store(namespace=(user_id, 'memories'))\n"
            "      ▼\n"
            "会话 B（全新 thread_id）：检索 Store 注入上下文 ─▶ 个性化回答"
        ),
        "pitfalls": [
            "`namespace` 设计要有清晰层级（如 `(tenant_id, user_id, 'profile')`），避免不同用户的长期记忆混在一起造成隐私泄露。",
            "热路径（同步）写记忆会增加响应延迟，生产环境对非实时记忆建议放到后台异步更新。",
        ],
        "checklist": [
            "理解短期记忆（Checkpointer）与长期记忆（Store）的本质区别",
            "掌握 `store.put()`、`store.get()` 和 `store.search()` 的命名空间用法",
            "能区分 Profile（结构化画像）和 Collection（事实清单）两种记忆存储策略",
        ],
        "challenge": "模拟开启两个完全不同的 `thread_id`，在第一个会话告诉 Agent 你的职业和偏好，在第二个会话验证它是否主动记住并应用。",
    },
    11: {
        "difficulty": "进阶",
        "duration": "约 35 分钟",
        "prerequisite": "L09 短期记忆",
        "prerequisite_link": "/lessons/lesson09",
        "apis": ["StateGraph", "START", "END", "add_node", "add_edge", "add_conditional_edges", "TypedDict"],
        "overview": (
            "当你不再满足于黑盒式的 `create_agent`，就需要 LangGraph 来精准掌控每一步执行流。"
            "本课从零构建状态图（StateGraph）：定义全局共享 State、编写 Node 节点函数、用普通边和条件边编排分支与循环。"
        ),
        "flow": (
            "START ─▶ [Node A: 意图识别]\n"
            "              │ (Conditional Edge)\n"
            "      ┌───────┴───────┐\n"
            "      ▼               ▼\n"
            "[Node B: 查库]   [Node C: 直接回答]\n"
            "      └───────┬───────┘\n"
            "              ▼\n"
            "             END"
        ),
        "pitfalls": [
            "Node 函数只需返回**需要更新的字段字典**，而不是覆盖整个 State；列表字段若想追加而非覆盖，必须使用 `Annotated[list, add_messages]` 或 `operator.add` Reducer。",
            "编写循环边时务必保证条件边存在通往 `END` 的退出路径，防止无限循环。",
        ],
        "checklist": [
            "理解 LangGraph 的三大核心要素：State（状态）、Node（节点）、Edge（边）",
            "掌握 Reducer（如 `add_messages`）如何合并节点返回的状态增量",
            "能独立用 `add_conditional_edges` 实现条件分支与循环回退",
        ],
        "challenge": "在 `StateGraph` 中加一个计数器字段 `attempts`，当校验节点判定输出不合格时自动回退重试，最多重试 2 次后强制结束。",
    },
    12: {
        "difficulty": "进阶",
        "duration": "约 40 分钟",
        "prerequisite": "L11 LangGraph 基础",
        "prerequisite_link": "/lessons/lesson11",
        "apis": ["Subgraph", "interrupt", "Command(resume=...)", "get_state_history", "update_state"],
        "overview": (
            "本课解锁 LangGraph 最具杀伤力的三大高阶能力：用**子图（Subgraph）**模块化拆解复杂流程；"
            "用**时间旅行（Time Travel）**回溯任意历史检查点并分叉重跑；用 **`interrupt()` + `Command(resume)`** 实现生产级人工审批（HITL）。"
        ),
        "flow": (
            "Node 1 ─▶ Node 2 ─▶ [interrupt() 暂停等待人工审批]\n"
            "                           │\n"
            "              用户点击「批准 / 修改参数」\n"
            "                           ▼\n"
            "                Command(resume=...) ─▶ 继续执行 Node 3 ─▶ END"
        ),
        "pitfalls": [
            "使用 `interrupt()` 时，恢复执行会**重新运行包含 `interrupt()` 的那个节点函数**，因此把有副作用的代码（如扣款、发邮件）放在 `interrupt()` 之后执行！",
            "时间旅行和中断恢复都强依赖 Checkpointer，图在 `compile(checkpointer=...)` 时必须传入检查点器。",
        ],
        "checklist": [
            "理解子图如何与父图共享或映射 State 字段",
            "掌握 `interrupt()` 暂停与 `Command(resume=...)` 恢复的标准写法",
            "能使用 `get_state_history` 查看历史快照并从指定 checkpoint 重新分叉执行",
        ],
        "challenge": "改造 HITL 示例，当人工审批输入 `reject` 时，让图路由到一个“取消并通知用户”的分支节点，而不是直接报错。",
    },
    13: {
        "difficulty": "进阶",
        "duration": "约 35 分钟",
        "prerequisite": "L12 LangGraph 高级用法",
        "prerequisite_link": "/lessons/lesson12",
        "apis": ["stream_mode='values'", "stream_mode='updates'", "stream_mode='messages'", "get_stream_writer"],
        "overview": (
            "AI 应用的等待时间通常较长，良好的流式体验直接决定产品质感。本课系统对比 LangGraph 的多种流式模式："
            "节点状态更新（updates）、完整快照（values）、逐 Token 输出（messages）以及自定义进度事件（custom）。"
        ),
        "flow": (
            "graph.stream(input, stream_mode=[...])\n"
            "  ├── 'updates'  ─▶ 每个节点执行完推送增量 diff（适合展示步骤进度）\n"
            "  ├── 'messages' ─▶ 实时推送 LLM token（适合打字机效果）\n"
            "  └── 'custom'   ─▶ 通过 get_stream_writer() 推送自定义业务进度"
        ),
        "pitfalls": [
            "前端同时需要“步骤状态”和“打字机文本”时，可以直接传 `stream_mode=['updates', 'messages']` 一次订阅多种事件流。",
            "在异步 Web 框架（FastAPI / SSE）中，优先使用 `astream()` 避免阻塞事件循环。",
        ],
        "checklist": [
            "能说清 `values`、`updates`、`messages`、`custom` 四种流式模式的区别",
            "掌握在节点内部用 `get_stream_writer()` 向上游推送自定义进度事件",
            "了解如何把 LangGraph 流式输出对接到前端 SSE 界面",
        ],
        "challenge": "在一个多节点图中启用 `stream_mode=['updates', 'custom']`，在耗时节点中分 3 次推送 30% / 60% / 100% 进度提示。",
    },
    14: {
        "difficulty": "实战",
        "duration": "约 45 分钟",
        "prerequisite": "L13 持久化与流式输出",
        "prerequisite_link": "/lessons/lesson13",
        "apis": ["StateGraph", "Agentic RAG", "SQL Graph", "Self-Correction"],
        "overview": (
            "综合检验前 13 课的所学！本课不再依赖封装好的高层 Agent，而是用纯 LangGraph 亲手搭建两个生产级实战项目："
            "**可控自修正 RAG 系统**（支持相关性评分与问题重写）和**带人工校验的自定义 SQL 工作流**。"
        ),
        "flow": (
            "用户提问 ─▶ 检索文档 ─▶ 相关性评分\n"
            "                         ├── 相关 ──▶ 生成回答 ─▶ END\n"
            "                         └── 不相关 ─▶ 改写查询词 ─▶ 重新检索"
        ),
        "pitfalls": [
            "在自修正 RAG（检索 -> 评分 -> 重写查询）中，务必加入 `retry_count` 上限，避免知识库本身没有答案时陷入死循环。",
            "把每个核心步骤（检索、评分、生成）拆成独立节点，便于通过 Langfuse 或本地日志定位到底是召回差还是生成差。",
        ],
        "checklist": [
            "能用 LangGraph 手写完整的检索-评分-重写-生成闭环 RAG 流程",
            "理解相比 `create_agent`，用 LangGraph 手写流程在可控性和可观测性上的优势",
            "能够独立调试图状态在各个节点间的流转数据",
        ],
        "challenge": "在自修正 RAG 图中增加一个“幻觉检查”节点：若生成的回答超出检索片段范围，自动附带免责提示。",
    },
    15: {
        "difficulty": "架构",
        "duration": "约 35 分钟",
        "prerequisite": "L14 LangGraph 实战",
        "prerequisite_link": "/lessons/lesson14",
        "apis": ["Supervisor", "Subagent", "Tool Delegation", "Multi-Agent"],
        "overview": (
            "当单个 Agent 需要挂载几十个工具、兼顾完全不同的领域指令时，Prompt 会变得臃肿、工具选型准确率断崖下跌。"
            "本课开启多代理（Multi-Agent）架构，学习最经典的 **主控 + 子代理（Supervisor / Subagents）** 模式，实现职责解耦与任务委托。"
        ),
        "flow": (
            "                ┌─▶ [日程子代理] (日历/提醒工具)\n"
            "用户 ─▶ [主控助理] ─▶ [邮件子代理] (收发邮件工具)\n"
            "                └─▶ [搜索子代理] (联网检索工具)"
        ),
        "pitfalls": [
            "子代理数量并非越多越好：每个子代理都意味着额外的 LLM 调用延迟和 Token 开销，只有当工具集/上下文边界清晰时才拆分。",
            "主控代理调用子代理的描述必须明确边界（什么场景归谁管），否则容易出现主控重复委托或踢皮球。",
        ],
        "checklist": [
            "理解单 Agent 遇到瓶颈时，为什么要演进到多代理架构",
            "掌握将专职子代理封装为主控代理可调用工具的设计模式",
            "能够平衡多代理的“上下文隔离收益”与“额外调用延迟成本”",
        ],
        "challenge": "在个人助理示例中新增一个“翻译专家子代理”，当用户需求同时包含“查日程 + 翻译成英文发邮件”时，观察主控如何编排协作。",
    },
    16: {
        "difficulty": "架构",
        "duration": "约 45 分钟",
        "prerequisite": "L15 多代理基础",
        "prerequisite_link": "/lessons/lesson15",
        "apis": ["Command(goto=...)", "Handoffs", "State Transition", "Multi-stage Support"],
        "overview": (
            "不同于 Supervisor 居中调度，**Handoffs（代理交接）** 让当前代理在识别到场景切换时，直接把控制权和上下文移交给下一个专职代理"
            "（例如：售前咨询 -> 技术排查 -> 退款专员），非常适合多阶段客服和状态机式业务流程。"
        ),
        "flow": (
            "用户 ─▶ [分诊代理] ──(Command.goto)──▶ [订单专员]\n"
            "             ▲                             │\n"
            "             └────(需要升级技术支持)────────▶ [技术专家]"
        ),
        "pitfalls": [
            "交接时要通过 `Command(goto=..., update=...)` 同步更新当前活跃代理标记，否则下一轮用户输入还会回到旧代理。",
            "务必为每个代理声明合法的交接目标，避免两个代理互相 `goto` 形成乒乓死循环。",
        ],
        "checklist": [
            "能对比 Supervisor（集中调度）与 Handoffs（去中心化交接）的适用场景",
            "掌握使用 `Command` 同时完成状态更新与控制权跳转",
            "理解多阶段客服系统中如何保持对话历史在交接后平滑延续",
        ],
        "challenge": "在客服交接流程中增加一个“满意度回访节点”，当订单或技术专员解决完问题后自动交接给回访代理。",
    },
    17: {
        "difficulty": "架构",
        "duration": "约 35 分钟",
        "prerequisite": "L15 多代理基础",
        "prerequisite_link": "/lessons/lesson15",
        "apis": ["Router", "Send", "Parallel Fan-out", "Structured Routing"],
        "overview": (
            "面对多源知识库（如 GitHub 文档、Notion、内部 Wiki），全部塞进一次检索既慢又不准。"
            "本课学习 **Router（路由器）** 模式：用轻量分类器或结构化输出先判别意图，再精准分发给一个或多个垂直专家并行处理并汇总。"
        ),
        "flow": (
            "                 ┌─▶ [代码库专家] ─┐\n"
            "用户问题 ─▶ [Router] ─▶ [文档专家]   ─┼─▶ [汇总合成] ─▶ 最终答案\n"
            "                 └─▶ [工单专家]   ─┘"
        ),
        "pitfalls": [
            "路由节点本身应优先使用低延迟、低成本的小模型 + 结构化输出，避免把路由做成性能瓶颈。",
            "复合问题可能同时命中多个领域，设计路由时要支持“多路并行派发（Fan-out）”而不仅是单选。",
        ],
        "checklist": [
            "掌握基于结构化输出实现高可靠性的意图路由器",
            "理解单路路由与多路并行派发（Map-Reduce / Send）的区别",
            "知道如何把多个垂直专家的局部结果融合成一致的最终回复",
        ],
        "challenge": "给路由器增加一个 `fallback` 默认分支，当用户输入完全不属于任何专业领域时，直接由通用问答节点快速响应。",
    },
    18: {
        "difficulty": "架构",
        "duration": "约 35 分钟",
        "prerequisite": "L17 路由器 (Router)",
        "prerequisite_link": "/lessons/lesson17",
        "apis": ["Progressive Disclosure", "Dynamic Tools", "Skill Loading", "On-demand Context"],
        "overview": (
            "如果一个 Agent 拥有 50 个业务技能，一开始就把全部说明书塞进 System Prompt，不仅烧钱还会严重分散注意力。"
            "本课介绍**渐进式技能加载（Progressive Disclosure）**：平时只暴露轻量技能目录，按需动态加载详细 SOP 和专用工具。"
        ),
        "flow": (
            "初始状态：仅加载轻量技能索引（名称 + 一句话简介）\n"
            "      │\n"
            "      ▼  用户提出特定领域需求\n"
            "按需调用 load_skill(name) ─▶ 注入该技能完整规范与专用上下文"
        ),
        "pitfalls": [
            "技能目录的简介要做到“互斥且清晰”，否则模型在第一步就会选错要加载的技能。",
            "动态加载进来的大段技能说明在任务结束后可考虑裁剪，避免污染后续无关对话。",
        ],
        "checklist": [
            "理解渐进式披露（Progressive Disclosure）如何解决上下文膨胀问题",
            "掌握按需加载技能说明与工具上下文的实现套路",
            "能在大型 SQL/运维助理场景中合理划分技能模块",
        ],
        "challenge": "仿照示例新增一个 `data_cleaning` 技能，包含专属规范说明，验证 Agent 仅在提到“数据清洗”时才触发加载。",
    },
    19: {
        "difficulty": "架构",
        "duration": "约 40 分钟",
        "prerequisite": "L18 多代理工具系统",
        "prerequisite_link": "/lessons/lesson18",
        "apis": ["Hybrid Workflow", "Deterministic + Agentic", "StateGraph", "Approval Gate"],
        "overview": (
            "真实企业系统极少是“纯自由发挥的 Agent”，也极少是“纯写死的脚本”，而是**确定性工作流 + 局部智能代理**的混合体。"
            "本课教你如何把固定业务规则（审批、校验、格式转换）用代码锁死，只在需要推理和泛化的节点嵌入 Agent。"
        ),
        "flow": (
            "[固定规则预处理] ─▶ [智能分析 Agent] ─▶ [确定性合规校验]\n"
            "                                              ├── 通过 ─▶ [自动执行]\n"
            "                                              └── 异常 ─▶ [人工兜底]"
        ),
        "pitfalls": [
            "工程黄金法则：能用确定性 Python 代码 100% 保证的逻辑（金额计算、权限判断、格式校验），绝不交给 LLM 碰运气。",
            "为混合工作流的每个关键边界定义清晰的输入输出契约（TypedDict / Pydantic），便于单元测试。",
        ],
        "checklist": [
            "能判断业务流程中哪些环节适合用确定性代码，哪些环节适合用 Agent",
            "掌握在 LangGraph 中混合编排普通函数节点与 Agent 节点",
            "理解如何通过确定性校验网关为 AI 输出兜底",
        ],
        "challenge": "设计一个“内容发布混合流”：Agent 负责生成文案 -> 确定性函数检查字数与违禁词 -> 不通过则打回重写，通过则输出发布 JSON。",
    },
    20: {
        "difficulty": "架构",
        "duration": "约 35 分钟",
        "prerequisite": "L19 自定义工作流",
        "prerequisite_link": "/lessons/lesson19",
        "apis": ["create_deep_agent", "Planning (Todo)", "Virtual Filesystem", "Deep Research"],
        "overview": (
            "进入第六阶段 **Deep Agents 框架**！面对“写一份深度调研报告”或“重构一个代码仓库”这类长链路、多步骤复杂任务，"
            "普通 ReAct Agent 很容易走着走着就忘了全局目标。Deep Agents 内置了任务规划（Planning）、文件系统卸载上下文和子代理委托三大支柱。"
        ),
        "flow": (
            "复杂长程任务 ─▶ [自动拆解 Todo 计划]\n"
            "                      │\n"
            "         ┌────────────┼────────────┐\n"
            "         ▼            ▼            ▼\n"
            "   [读写文件落盘]  [子代理并行调研]  [汇总撰写长报告]"
        ),
        "pitfalls": [
            "Deep Agents 往往会连续执行多轮规划和文件操作，建议先用小规模任务和明确的退出目标测试，观察 Token 消耗。",
            "运行本阶段前请确保已安装 `deepagents` 包（`pip install -U deepagents`）。",
        ],
        "checklist": [
            "理解 Deep Agents 相比普通 ReAct Agent 的三大核心增强（规划、文件系统、子代理）",
            "掌握 `create_deep_agent` 的基础初始化与运行方式",
            "明白为什么把中间调研产物写入“文件”能显著提升长任务稳定性",
        ],
        "challenge": "给 Deep Agent 下达一个 3 步研究任务（如对比 3 个 Python Web 框架并输出 Markdown 表格），观察它如何拆解计划并逐步推进。",
    },
    21: {
        "difficulty": "架构",
        "duration": "约 45 分钟",
        "prerequisite": "L20 Deep Agents 概述",
        "prerequisite_link": "/lessons/lesson20",
        "apis": ["StateBackend", "FilesystemBackend", "StoreBackend", "CompositeBackend", "SandboxBackend"],
        "overview": (
            "Deep Agents 的文件系统工具（ls/read/write/edit）底层由可插拔的 **Backend 存储后端** 驱动。"
            "本课全面剖析内存态 StateBackend、本地磁盘 FilesystemBackend、跨会话 StoreBackend、按路径分流的 CompositeBackend，以及安全隔离的沙箱执行后端。"
        ),
        "flow": (
            "Agent 文件操作 (read / write / execute)\n"
            "                │\n"
            "      ┌─────────┴──────────┐\n"
            "      ▼                    ▼\n"
            "CompositeBackend 按路径路由：\n"
            "  /scratch/*  ──▶ StateBackend (临时会话内存)\n"
            "  /memories/* ──▶ StoreBackend (跨会话持久化)\n"
            "  /workspace/* ─▶ Filesystem / SandboxBackend (真实磁盘或隔离容器)"
        ),
        "pitfalls": [
            "使用 `FilesystemBackend` 操作真实本地目录时，务必限定根目录边界（virtual_mode / root_dir），防止 Agent 误改仓库外的文件。",
            "允许 Agent 执行 Shell / Python 代码时，生产环境一定要使用 `SandboxBackend` 隔离容器，避免宿主机安全风险。",
        ],
        "checklist": [
            "能根据场景在 StateBackend、FilesystemBackend、StoreBackend 和 SandboxBackend 间做出正确选型",
            "掌握 `CompositeBackend` 按路径前缀组合多种存储后端的技巧",
            "了解自定义 SandboxBackend（参见本页附录 `lesson21_OpenSandboxBackend.py`）的扩展接口",
        ],
        "challenge": "配置一个 `CompositeBackend`：让 `/notes/` 写入持久化 Store，让 `/tmp/` 仅保存在当前会话的 State 中，运行并验证两者生命周期差异。",
    },
    22: {
        "difficulty": "架构",
        "duration": "约 35 分钟",
        "prerequisite": "L21 Backend 存储后端",
        "prerequisite_link": "/lessons/lesson21",
        "apis": ["subagents", "task tool", "Context Isolation", "create_deep_agent"],
        "overview": (
            "长任务最怕上下文爆炸。Deep Agents 通过 **Subagents 子代理系统**，让主代理把“深度搜索”“代码审查”“数据清洗”等重活"
            "委托给拥有独立上下文窗口的子代理执行，子代理干完活只把精炼结论汇报回来，主上下文始终清爽。"
        ),
        "flow": (
            "主 Deep Agent (保持干净的全局规划上下文)\n"
            "      │ 调用 task(subagent='researcher', prompt=...)\n"
            "      ▼\n"
            "子代理独立上下文（疯狂搜索/读 20 篇资料/试错）\n"
            "      │ 只返回 300 字精炼摘要\n"
            "      ▼\n"
            "主 Deep Agent 汇总决策"
        ),
        "pitfalls": [
            "给子代理分配任务时，Prompt 必须交代清楚“输入背景 + 期望输出格式”，因为子代理默认看不到主代理的完整聊天历史。",
            "子代理可以配置不同模型（如主代理用强推理模型，子代理用快速低价模型），大幅优化成本与速度。",
        ],
        "checklist": [
            "理解 Deep Agents 中“预定义 subagents”与“通用临时 task 委托”的区别",
            "明白子代理机制如何实现上下文隔离（Context Isolation）",
            "掌握为主代理和子代理分配不同模型与专属工具集的配置方法",
        ],
        "challenge": "定义两个子代理：`code_writer` 和 `code_reviewer`，让主代理先委托写一段工具代码，再把结果交给 reviewer 审查并输出最终版。",
    },
    23: {
        "difficulty": "架构",
        "duration": "约 40 分钟",
        "prerequisite": "L22 子代理系统",
        "prerequisite_link": "/lessons/lesson22",
        "apis": ["skills", "SKILL.md", "Backend + Skills", "Personalized Assistant"],
        "overview": (
            "Skills（技能系统）是把团队 SOP、领域最佳实践、模板和脚本打包成标准化目录（`SKILL.md`）的现代范式。"
            "本课结合本仓库 `skills/` 目录实战演练 Deep Agents 如何发现、按需读取并执行技能，打造可复用、可扩展的个性化专家助手。"
        ),
        "flow": (
            "skills/<skill-name>/SKILL.md (YAML 元数据 + 详细操作规范)\n"
            "               │\n"
            "               ▼  启动时扫描轻量元信息\n"
            "    命中场景 ─▶ 按需读取 SKILL.md 全文 ─▶ 按规范调用工具交付成果"
        ),
        "pitfalls": [
            "`SKILL.md` 顶部的 `name` 和 `description` 是触发技能的关键路由依据，写明“什么时候用、什么时候不用”能显著减少误触发。",
            "技能目录路径需与 Backend 挂载路径保持一致，否则 Agent 读不到技能正文。",
        ],
        "checklist": [
            "理解标准 `SKILL.md` 的目录结构与元数据规范",
            "掌握将 `skills/` 目录与 Deep Agents Backend 协同挂载的方法",
            "能够把日常重复性工作流沉淀为一个可复用的 Skill",
        ],
        "challenge": "在仓库 `skills/` 目录下新建一个你自己的小技能（如 `weekly-report/SKILL.md`），定义周报格式规范并让 Agent 按规范生成一份周报。",
    },
    24: {
        "difficulty": "架构",
        "duration": "约 40 分钟",
        "prerequisite": "L23 技能系统 (Skills)",
        "prerequisite_link": "/lessons/lesson23",
        "apis": ["memory", "AGENTS.md", "interrupt_on", "permissions", "HITL"],
        "overview": (
            "给 Deep Agent 赋予读写文件和执行命令的能力后，**记忆持久化**与**安全权限护栏**就成了上线前的必修课。"
            "本课详解 `memory` 长期指令文件加载、细粒度 `permissions` 权限控制，以及对高危工具配置 `interrupt_on` 强制人工确认。"
        ),
        "flow": (
            "Agent 发起敏感操作 (write_file / delete / execute)\n"
            "               │\n"
            "               ▼\n"
            "     [permissions 策略检查] ──(拒绝)──▶ 拦截并返回无权限\n"
            "               │ (需审批: interrupt_on)\n"
            "               ▼\n"
            "       暂停等待人工批准 ─▶ 允许后放行执行"
        ),
        "pitfalls": [
            "切勿对生产环境的写/删/执行工具放开无审批自动执行；至少对破坏性操作配置 `interrupt_on`。",
            "记忆文件（如 `AGENTS.md`）建议保持精炼，避免把过时或互相冲突的规则堆在一起。",
        ],
        "checklist": [
            "掌握为 Deep Agent 挂载长期记忆文件与用户偏好存储的方法",
            "理解 `interrupt_on` 如何对指定工具触发人工介入审批（HITL）",
            "能为不同角色配置最小权限原则（Least Privilege）的访问控制",
        ],
        "challenge": "为 `write_file` 工具开启 `interrupt_on` 审批拦截，测试当人工选择“拒绝”时 Agent 是否能优雅解释而不会崩溃。",
    },
    25: {
        "difficulty": "架构",
        "duration": "约 40 分钟",
        "prerequisite": "L24 记忆与权限控制",
        "prerequisite_link": "/lessons/lesson24",
        "apis": ["MCP (Model Context Protocol)", "ACP (Agent Client Protocol)", "stdio / HTTP Transport", "Multimodal"],
        "overview": (
            "生态互联的时代，不需要为每个外部服务重复造工具轮子！本课详解两大开放协议："
            "**MCP**（让 Agent 标准化接入任意外部数据源和工具服务器，含本仓库自带的 `mcp_server_stdio.py` / `mcp_server_http.py`）与 "
            "**ACP**（标准化 Agent 客户端通信协议），并展示工具拦截器与多模态输入实践。"
        ),
        "flow": (
            "Deep Agent ◀── MCP Client ──▶ MCP Server (stdio / HTTP)\n"
            "     │                              ├── 本地文件 / 计算器工具\n"
            "     │                              └── 第三方 API / 搜索服务\n"
            "     ▼\n"
            "ACP Server ◀── 标准化协议 ──▶ IDE / 外部客户端"
        ),
        "pitfalls": [
            "使用 HTTP 模式 MCP Server 时，请先在另一个终端启动 `python mcp_server_http.py`，再运行客户端 Demo。",
            "stdio 模式的 MCP Server 绝对不要在服务端代码里随意 `print()` 调试日志到 stdout，否则会破坏 JSON-RPC 通信协议（日志应打到 stderr）。",
        ],
        "checklist": [
            "理解 MCP 的 Client-Server 架构以及 `stdio` 与 `HTTP/SSE` 两种传输方式的区别",
            "能成功运行本仓库自带的 MCP Server 并让 Agent 动态发现和调用远端工具",
            "了解 ACP 协议在 Agent 与外部客户端（如 IDE）解耦中的作用",
        ],
        "challenge": "在 `mcp_server_stdio.py` 中新增一个自定义工具函数，不改动 Agent 业务提示词，直接运行客户端验证 Agent 是否自动发现并调用它。",
    },
    26: {
        "difficulty": "工程化",
        "duration": "约 40 分钟",
        "prerequisite": "L20 Deep Agents 概述",
        "prerequisite_link": "/lessons/lesson20",
        "apis": ["Langfuse", "CallbackHandler", "Trace & Span", "Prompt Management", "Evaluation"],
        "overview": (
            "没有可观测性的 AI 应用上线就是“盲人摸象”。本课围绕开源可观测平台 **Langfuse**，系统实战："
            "全链路 Trace/Span 追踪、Token 成本与延迟监控、Prompt 云端版本管理，以及基于数据集的自动化回归评估（Eval）。"
        ),
        "flow": (
            "Agent 运行 ─▶ CallbackHandler 自动采集 Trace / Span / Token / Cost\n"
            "                                      │\n"
            "                                      ▼\n"
            "              Langfuse 控制台 ─▶ 定位慢节点 / 坏回答 ─▶ 数据集回归评测"
        ),
        "pitfalls": [
            "在短生命周期脚本中运行完 Langfuse 回调后，记得调用 `langfuse.flush()`，避免进程退出太快导致最后几条 Trace 还没发出去。",
            "不要把未脱敏的用户敏感信息直接原样上报到第三方云端监控，生产环境建议私有化部署 Langfuse 或先做脱敏处理。",
        ],
        "checklist": [
            "能在 Langfuse 界面读懂一次复杂 Agent 调用的 Trace 树、每步耗时与 Token 消耗",
            "掌握将 Prompt 从代码解耦到 Langfuse 进行版本管理的方法",
            "理解构建黄金测试集（Dataset）与自动化评估指标对迭代 Agent 的价值",
        ],
        "challenge": "用 Langfuse 对比同一任务在两个不同 Prompt 版本下的输出质量和 Token 消耗，记录下你的优化结论。",
    },
    27: {
        "difficulty": "工程化",
        "duration": "约 35 分钟",
        "prerequisite": "L26 Langfuse 可观测性与测试",
        "prerequisite_link": "/lessons/lesson26",
        "apis": ["Agent Chat UI", "langgraph.json", "LangGraph Server", "Production Deployment"],
        "overview": (
            "最后一课：把命令行里的 Python 脚本变成真正可交互的产品！本课带你用 LangGraph Server 暴露标准 API，"
            "接入官方 **Agent Chat UI** 实现流式对话、工具调用可视化与人工审批交互，并梳理迈向生产部署的完整清单。"
        ),
        "flow": (
            "Python Agent / LangGraph 图\n"
            "        │  langgraph.json 配置导出\n"
            "        ▼\n"
            "LangGraph Server (本地 / 生产 API)\n"
            "        │  SSE 流式接口\n"
            "        ▼\n"
            "Agent Chat UI (浏览器交互界面 · 工具卡片 · HITL 审批)"
        ),
        "pitfalls": [
            "前端 Agent Chat UI 连接本地服务失败时，优先检查服务端端口、Graph 名称（Assistant ID）以及跨域 CORS 配置。",
            "上线生产前务必核对：API Key 权限隔离、Checkpointer 替换为持久化数据库（如 Postgres）、限流与可观测监控全开启。",
        ],
        "checklist": [
            "掌握将自己的 Agent/Graph 通过标准服务暴露给前端 UI 的流程",
            "能够完成从本地开发调试到可观测、可交互生产部署的闭环认知",
            "恭喜完成全部 27 课！现在可以挑选一个真实工作痛点，搭建属于你自己的 AI Agent 产品",
        ],
        "challenge": "把你在前面课程里改造得最满意的一个 Agent（如 RAG、SQL 或 Deep Agent）接入 Agent Chat UI，完成一次端到端浏览器对话演示。",
    },
}
