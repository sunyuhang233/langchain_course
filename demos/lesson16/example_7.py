"""
Lesson 16 - 示例 7：自动交接 - 方式2：条件边路由
源文件: lesson16_multi_agent_handoffs.py (example_7)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()
from langgraph.graph import START
from pydantic import BaseModel, Field
from typing import Literal, Optional

def example_7():
    """
    示例 7：自动交接 - 方式2：条件边路由

    目标：使用条件边函数实现自动交接
    知识点：
      - 工具更新 State 字段
      - 条件边函数根据 State 决定路由
      - 灵活的多分支路由
    """
    print("\n===== 示例 7：自动交接 - 方式2：条件边路由 =====")
    print("✅ 工具更新状态，条件边函数决定路由")

    from langgraph.graph import StateGraph, END, START
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph.message import add_messages
    from langgraph.types import Command
    from langchain.agents.middleware import AgentState
    from langchain.tools import ToolRuntime, tool
    from langchain.messages import ToolMessage
    from typing import NotRequired, Literal, Annotated
    from langchain_core.messages import AnyMessage
    from langchain.chat_models import init_chat_model

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 定义共享状态
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    class RouterState(AgentState):
        """路由状态。"""

        next_agent: NotRequired[Literal["sales", "support", "end"]]

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 定义交接工具（更新 State 字段，不使用 goto）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    @tool
    def transfer_to_sales(runtime: ToolRuntime) -> Command:
        """转接到销售代理。"""
        print("[交接触发] 从客服转接到销售")
        return Command(
            graph=Command.PARENT,
            update={
                "messages": [ToolMessage(content="已转接销售", tool_call_id=runtime.tool_call_id)],
                "next_agent": "sales",  # ← 更新状态字段，让条件边决定路由
            },
        )

    @tool
    def transfer_to_support(runtime: ToolRuntime) -> Command:
        """转接到售后支持。"""
        print("[交接触发] 从客服转接到售后")
        return Command(
            graph=Command.PARENT,
            update={
                "messages": [ToolMessage(content="已转接售后", tool_call_id=runtime.tool_call_id)],
                "next_agent": "support",  # ← 更新状态字段
            },
        )

    @tool
    def get_product_price(product_id: str) -> str:
        """查询产品价格。"""
        prices = {"P001": 5999, "P002": 7999}
        return f"产品 {product_id} 价格：{prices.get(product_id, '未知')}"

    @tool
    def process_return(order_id: str) -> str:
        """处理退货。"""
        return f"订单 {order_id} 退货已处理"

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 创建代理节点
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 入口代理（负责判断用户意图并交接）
    entry_agent = create_agent(
        model=model,
        tools=[transfer_to_sales, transfer_to_support],
        system_prompt="你是客服入口，根据用户意图使用工具转接：购买相关转 sales，售后问题转 support。",
    )

    # 销售代理
    sales_agent = create_agent(
        model=model,
        tools=[get_product_price],
        system_prompt="你是销售代理，处理购买咨询。",
    )

    # 售后代理
    support_agent = create_agent(
        model=model,
        tools=[process_return],
        system_prompt="你是售后代理，处理退货等售后问题。",
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 条件边函数：根据 State 字段决定路由
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def route_by_state(state: RouterState) -> str:
        """根据 next_agent 字段决定路由。"""
        next_agent = state.get("next_agent", "")
        print(f"[条件边判断] next_agent={next_agent}")
        if next_agent == "sales":
            return "sales"
        elif next_agent == "support":
            return "support"
        return END  # 默认结束

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 构建 StateGraph
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 构建多节点图（条件边路由）---")

    graph = StateGraph(RouterState)
    graph.add_node("entry", entry_agent)
    graph.add_node("sales", sales_agent)
    graph.add_node("support", support_agent)

    # 入口边
    graph.add_edge(START, "entry")

    # 条件边：entry → sales 或 support 或 END
    graph.add_conditional_edges(
        "entry",
        route_by_state,
        {"sales": "sales", "support": "support", END: END},
    )

    # 子代理结束后返回 entry 或直接结束
    graph.add_edge("sales", END)
    graph.add_edge("support", END)

    compiled_graph = graph.compile(checkpointer=InMemorySaver())

    print(
        """
图结构（条件边路由）：
┌─────────────┐
│ START       │
└──────┬──────┘
       ↓
┌─────────────┐     Command(graph=Command.PARENT, update={"next_agent": "sales"})
│ entry       │ ───────────────────────────────────────→
│ (客服入口)   │                                      │
└──────┬──────┘                                      │
       │                                             │
       ├──────────────────────────────┐              │
       │ next_agent="sales"           │ next_agent="support"
       ↓                              ↓              ↓
┌─────────────┐               ┌─────────────┐    ┌───────┐
│ sales       │               │ support     │    │ END   │
│ (销售)      │               │ (售后)      │    └───────┘
└──────┬──────┘               └──────┬──────┘
       ↓                              ↓
  ┌───────┐                      ┌───────┐
  │ END   │                      │ END   │
  └───────┘                      └───────┘

关键区别（与 example_6 对比）：
- example_6: goto 直接跳转，无需条件边
- example_7: 更新状态字段，条件边函数决定路由（更灵活）
"""
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试条件边路由
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 测试条件边路由 ---")
    config = {"configurable": {"thread_id": "router-001"}, "callbacks": [langfuse_handler]}

    # 测试1：购买意图 → 自动交接到 sales
    print("\n[测试1] 用户想购买 - 自动交接")
    result1 = compiled_graph.invoke(
        {"messages": [("user", "你好，我想买一个手机")]},
        config=config,
    )
    print(f"最终回复：{result1['messages'][-1].content}")
    print(f"经过节点：next_agent={result1.get('next_agent', '未设置')}")

    # 测试2：售后问题 → 自动交接到 support
    print("\n[测试2] 用户要退货 - 自动交接")
    result2 = compiled_graph.invoke(
        {"messages": [("user", "我要退货，订单 ORD001")]},
        config={"configurable": {"thread_id": "router-002"}, "callbacks": [langfuse_handler]},
    )
    print(f"最终回复：{result2['messages'][-1].content}")
    print(f"经过节点：next_agent={result2.get('next_agent', '未设置')}")

    print("\n--- 关键点 ---")
    print(
        """
1. 工具返回 Command(graph=Command.PARENT, update={"next_agent": "xxx"})
2. 条件边函数 route_by_state 根据状态字段决定路由
3. 可以灵活实现多分支路由（sales / support / END）
4. 与 example_6 对比：
   - example_6 (goto): 直接跳转，代码简洁
   - example_7 (条件边): 更灵活，可多分支
"""
    )

if __name__ == "__main__":
    example_7()
