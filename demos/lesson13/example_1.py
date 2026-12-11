"""
Lesson 13 - 示例 1：检查点持久化 - PostgresSaver
源文件: lesson13_langgraph_streaming.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from dotenv import load_dotenv
import asyncio
load_dotenv()
langfuse_handler = CallbackHandler()
DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"

def get_checkpointer(db_uri: str = DB_URI, max_size: int = 5, setup: bool = True) -> PostgresSaver:
    """
    创建 PostgresSaver 检查点保存器（使用连接池）。

    参数:
        db_uri: 数据库连接字符串
        max_size: 连接池最大连接数
        setup: 是否执行 setup() 创建表结构（首次运行需要）

    返回:
        PostgresSaver 实例

    使用示例:
        checkpointer = get_checkpointer()
        agent = create_agent(model, tools=[...], checkpointer=checkpointer)
    """
    connection_kwargs = {
        "autocommit": True,  # 【必须】关闭隐式事务。因为 setup() 需要执行 CREATE INDEX CONCURRENTLY，该命令不能在事务块内运行
        "prepare_threshold": 0,  # 【推荐】关闭预编译语句。防止连接池在多进程/重启后出现 "Cached plan must not change result type" 报错
        "row_factory": dict_row,  # 【推荐】将查询结果转为字典格式（如 {"thread_id": "xxx"}），方便 LangGraph 底层按字段名读取
    }
    pool = ConnectionPool(
        conninfo=db_uri,
        max_size=max_size,  # 连接池最大连接数。限制并发请求数量，保护数据库连接资源
        kwargs=connection_kwargs,
    )

    checkpointer = PostgresSaver(pool)
    if setup:
        checkpointer.setup()  # 首次运行必须调用，创建 checkpoint 表结构

    return checkpointer

def example_1():
    """
    示例 1：检查点持久化 - PostgresSaver

    目标：掌握使用 PostgresSaver 实现对话状态持久化
    知识点：
      - PostgresSaver 在 PostgreSQL 中持久化检查点
      - 使用 thread_id 区分不同对话
      - 中断后恢复对话状态
    """
    print("\n===== 示例 1：检查点持久化 - PostgresSaver =====")

    from langchain.agents import create_agent
    from langchain.tools import tool

    # 定义工具
    @tool
    def get_user_info(user_id: str) -> str:
        """
        查询用户信息。

        参数:
            user_id: 用户 ID

        返回:
            用户详细信息
        """
        user_db = {
            "u001": {"name": "张三", "age": 30, "city": "北京", "level": "VIP"},
            "u002": {"name": "李四", "age": 25, "city": "上海", "level": "普通会员"},
            "u003": {"name": "王五", "age": 35, "city": "深圳", "level": "黄金会员"},
        }
        user = user_db.get(user_id, {})
        if user:
            return f"姓名: {user['name']}, 年龄: {user['age']}, 城市: {user['city']}, 等级: {user['level']}"
        return f"未找到用户 {user_id}"

    @tool
    def get_order_history(user_id: str, limit: int = 5) -> str:
        """
        查询用户的历史订单。

        参数:
            user_id: 用户 ID
            limit: 返回订单数量限制

        返回:
            订单历史列表
        """
        orders_db = {
            "u001": [
                {"order_id": "ORD1001", "product": "iPhone 15", "amount": 7999, "date": "2024-01-10"},
                {"order_id": "ORD1002", "product": "AirPods Pro", "amount": 1999, "date": "2024-02-15"},
                {"order_id": "ORD1003", "product": "MacBook Air", "amount": 9999, "date": "2024-03-20"},
            ],
            "u002": [
                {"order_id": "ORD2001", "product": "iPad Air", "amount": 4999, "date": "2024-01-20"},
            ],
        }
        orders = orders_db.get(user_id, [])
        if not orders:
            return f"用户 {user_id} 暂无订单记录"

        results = []
        for order in orders[:limit]:
            results.append(f"订单 {order['order_id']}: {order['product']} - ¥{order['amount']} ({order['date']})")
        return "\n".join(results)

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 初始化 PostgresSaver 检查点保存器（使用连接池）
    checkpointer = get_checkpointer()

    # 创建带持久化的 Agent
    agent = create_agent(
        model=model,
        tools=[get_user_info, get_order_history],
        system_prompt="你是一个电商客服助手，帮助用户查询个人信息和订单历史。",
        checkpointer=checkpointer,  # 直接传入 checkpointer
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：create_agent 内部封装 StateGraph 详解
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangChain v1 的高层 Agent API，内部封装了 StateGraph。
    #
    # ┌─────────────────────────────────────────────────┐
    # │         create_agent 内部的 StateGraph          │
    # │                                                 │
    # │    START                                        │
    # │      │                                          │
    # │      ▼                                          │
    # │  ┌──────────┐                                   │
    # │  │  agent   │  ← 模型调用节点                    │
    # │  │ (节点)   │    - 调用 LLM                      │
    # │  └──────────┘    - 决定是否调用工具               │
    # │      │                                          │
    # │      ▼                                          │
    # │  ┌──────────────────────┐                       │
    # │  │ should_continue?     │  ← 条件路由            │
    # │  │ (条件边)             │    - 有 tool_calls     │
    # │  └──────────────────────┘      → tools          │
    # │      │                      - 无 tool_calls     │
    # │      │                        → END             │
    # │      ├──── 有工具调用 ────▶ tools 节点           │
    # │      └─────────────────────────────────         │
    # │      └──── 无工具调用 ────▶ END                  │
    # │      │                                          │
    # │      ▼                                          │
    # │  ┌──────────┐                                   │
    # │  │  tools   │  ← 工具执行节点                    │
    # │  │ (节点)   │    - 执行 tool_calls               │
    # │  └──────────┘    - 结果追加到 messages           │
    # │      │                                          │
    # │      ▼                                          │
    # │  ┌──────────┐                                   │
    # │  │  agent   │  ← 循环回 agent（ReAct 循环）      │
    # │  └──────────┘                                   │
    # │      │                                          │
    # │      ... (循环直到无工具调用)                    │
    # │      │                                          │
    # │      ▼                                          │
    # │    END                                          │
    # │                                                 │
    # └─────────────────────────────────────────────────┘
    #
    # 内部状态定义：
    #   class AgentState(TypedDict):
    #       messages: Annotated[list[Message], add_messages]
    #
    # 内部节点名（固定）：
    #   "agent" → 模型调用节点（这就是 interrupt_before=["agent"] 的来源）
    #   "tools" → 工具执行节点（这就是 interrupt_before=["tools"] 的来源）
    #
    # ReAct 循环：
    #   Reason（agent 思考）→ Act（tools 执行）→ Observe（agent 观察结果）
    #   循环直到 agent 不再调用工具，直接回复用户
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 如果用 StateGraph 手动实现 create_agent：
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    #   from langgraph.graph import StateGraph, START, END
    #   from langgraph.graph.message import add_messages
    #
    #   class AgentState(TypedDict):
    #       messages: Annotated[list[Message], add_messages]
    #
    #   def agent_node(state):
    #       response = model.invoke(state["messages"])
    #       return {"messages": [response]}
    #
    #   def tools_node(state):
    #       tool_calls = state["messages"][-1].tool_calls
    #       # 执行工具，返回 ToolMessage...
    #       return {"messages": tool_messages}
    #
    #   def should_continue(state):
    #       if state["messages"][-1].tool_calls:
    #           return "tools"
    #       return END
    #
    #   builder = StateGraph(AgentState)
    #   builder.add_node("agent", agent_node)
    #   builder.add_node("tools", tools_node)
    #   builder.add_edge(START, "agent")
    #   builder.add_conditional_edges("agent", should_continue)
    #   builder.add_edge("tools", "agent")
    #   graph = builder.compile(checkpointer=checkpointer)
    #
    #   # ↑ 这 15+ 行代码 = create_agent 的 1 行代码
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # create_agent vs StateGraph 对比：
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # ┌──────────────────┬─────────────────────────┬─────────────────────────┐
    # │                  │ StateGraph（手动构建）    │ create_agent（预构建）  │
    # ├──────────────────┼─────────────────────────┼─────────────────────────┤
    # │ 代码量            │ ~15-30 行                │ 1 行                    │
    # ├──────────────────┼─────────────────────────┼─────────────────────────┤
    # │ 控制粒度          │ 细粒度，完全自定义         │ 粗粒度，开箱即用           │
    # ├──────────────────┼─────────────────────────┼─────────────────────────┤
    # │ 节点              │ 自定义任意节点名          │ 固定: "agent", "tools"  │
    # ├──────────────────┼─────────────────────────┼─────────────────────────┤
    # │ 状态              │ 自定义任意状态字段         │ 固定: messages          │
    # ├──────────────────┼─────────────────────────┼─────────────────────────┤
    # │ 路由逻辑          │ 自定义条件函数            │ 固定: ReAct 循环        │
    # ├──────────────────┼─────────────────────────┼─────────────────────────┤
    # │ 适用场景          │ 自定义工作流、审批流程     │ Agent 对话、工具调用     │
    # ├──────────────────┼─────────────────────────┼─────────────────────────┤
    # │ 学习曲线          │ 陡峭                     │ 平缓                    │
    # └──────────────────┴─────────────────────────┴─────────────────────────┘
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 课程设计逻辑：
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    #   Lesson 11-12: StateGraph（先学底层原理）
    #       ↓ 理解了图结构、节点、边、状态管理
    #
    #   Lesson 13: create_agent（再学高层 API）
    #       ↓ 知道它不是魔法，就是预构建的 StateGraph
    #
    #   未来实战:
    #       ↓ 根据需求选择
    #       - 简单 Agent → create_agent（快速）
    #       - 复杂工作流 → StateGraph（灵活）
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 定义配置（包含 thread_id）
    # thread_id 用于区分不同的对话会话
    config = {"configurable": {"thread_id": "session-1"}, "callbacks": [langfuse_handler]}

    # 第一轮对话
    print("\n--- 第一轮对话 ---")
    result1 = agent.invoke(
        {"messages": [("user", "帮我查询用户 u001 的信息")]},
        config=config,
    )
    print(f"AI: {result1['messages'][-1].content}")

    # 第二轮对话（使用相同的 thread_id，Agent 会记住之前的上下文）
    print("\n--- 第二轮对话（相同 thread_id，自动恢复上下文）---")
    result2 = agent.invoke(
        {"messages": [("user", "他的订单有哪些？")]},
        config=config,
    )
    print(f"AI: {result2['messages'][-1].content}")

    # 新对话（使用不同的 thread_id）
    print("\n--- 新对话（不同 thread_id，独立上下文）---")
    new_config = {"configurable": {"thread_id": "session-2"}, "callbacks": [langfuse_handler]}
    result3 = agent.invoke(
        {"messages": [("user", "他的订单有哪些？")]},
        config=new_config,
    )
    print(f"AI: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
