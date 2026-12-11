"""
Lesson 08 - 示例 4：上下文生命周期管理
源文件: lesson08_context_engineering.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from langgraph.store.memory import InMemoryStore
from langgraph.store.sqlite import SqliteStore
from langgraph.types import Command
from langchain_core.messages import ToolMessage
from dataclasses import dataclass
from typing import Any, NotRequired
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_4():
    """
    示例 4：上下文生命周期管理

    目标：理解不同上下文的生命周期
    知识点：
      - Context：单次调用生命周期
      - State：对话生命周期
      - Store：永久生命周期
    """
    print("\n===== 示例 4：上下文生命周期管理 =====")

    @dataclass
    class SessionContext:
        """会话上下文：单次调用有效。"""

        session_id: str
        request_source: str  # "web", "mobile", "api"

    # Store 用于永久存储
    lifecycle_store = InMemoryStore()

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：InMemoryStore（再次使用）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 同上，InMemoryStore 是非持久化的。
    # 这里命名为 lifecycle_store 是为了语义清晰，
    # 实际类型和行为与 example_3 中的 store 完全相同。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    @tool
    def log_request(runtime: ToolRuntime[SessionContext]) -> str:
        """
        记录请求日志。
        Context 在单次请求中有效。
        """
        ctx = runtime.context
        message = f"[{ctx.session_id}] 来源: {ctx.request_source}"

        # 存储到 Store（永久有效）
        lifecycle_store.put(("logs",), ctx.session_id, {"source": ctx.request_source})

        return f"请求已记录: {message}"

    @tool
    def get_request_history(runtime: ToolRuntime[SessionContext]) -> str:
        """获取请求历史（从 Store）。"""

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：store.search()
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # store.search(namespace_prefix) 按 namespace
        # 前缀搜索所有匹配的条目。
        #
        # 参数：
        #   namespace_prefix: 元组，前缀匹配
        #     ("logs",) 会匹配所有 ("logs",) 下的条目
        #
        # 返回：
        #   List[StoreItem] — StoreItem 列表
        #   每个 item 同样有 .value、.key 等属性
        #
        # 与 store.get() 的区别：
        #   get  → 需要精确的 namespace + key
        #   search → 按前缀批量获取，不需要知道 key
        #
        # 适用场景：
        #   "获取某个用户的所有日志"
        #   "列出所有某种类型的记录"
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        print(runtime)
        print("\n=====  =====")
        print(lifecycle_store)
        logs = lifecycle_store.search(("logs",))
        if not logs:
            return "暂无历史记录"
        return f"共 {len(logs)} 条记录"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[log_request, get_request_history],
        system_prompt="你是一个请求日志管理助手。",
        context_schema=SessionContext,
        store=lifecycle_store,
    )

    print("\n--- 测试 1：记录请求 ---")
    result1 = agent.invoke(
        {"messages": [("user", "记录这次请求")]},
        config={"callbacks": [langfuse_handler]},
        context=SessionContext(session_id="S001", request_source="web"),
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：查看历史 ---")
    result2 = agent.invoke(
        {"messages": [("user", "查看请求历史")]},
        config={"callbacks": [langfuse_handler]},
        context=SessionContext(session_id="S002", request_source="mobile"),
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
