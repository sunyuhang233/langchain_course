"""
Lesson 16 - 示例 5：手动交接模式 - 共享状态的电商客服系统
源文件: lesson16_multi_agent_handoffs.py (example_5)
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

def example_5():
    """
    示例 5：手动交接模式 - 共享状态的电商客服系统

    ⚠️ 重要说明：这是手动交接模式，不是真正的自动交接！

    目标：理解手动交接与共享状态的机制
    知识点：
      - 手动交接：外部代码控制代理切换（非自动）
      - 共享状态：通过 checkpointer 跨代理共享 State
      - State 持久化：state_schema vs context_schema 的区别
      - Command 的作用：更新状态，但不会自动跳转代理

    真正的自动交接需要：
      - 方式1：Command(goto="agent_name") 跳转到指定节点
      - 方式2：构建多节点图，使用条件路由
      - 方式3：Supervisor 模式统一调度

    本示例演示的是"模拟交接"——代理之间共享状态，
    但切换是由外部代码手动控制的。
    """
    print("\n===== 示例 5：手动交接模式 - 共享状态演示 =====")
    print("⚠️ 注意：这是手动交接，代理切换由外部代码控制")

    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.types import Command
    from langchain.tools import ToolRuntime, tool
    from langchain.agents.middleware import AgentState
    from typing import NotRequired, Literal, Optional

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # State vs context_schema 的区别
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print(
        """
╔══════════════════════════════════════════════════════════════╗
║                    State vs context_schema                    ║
╠══════════════════════════════════════════════════════════════╣
║ 特性          │ State (state_schema)  │ context_schema       ║
╠══════════════════════════════════════════════════════════════╣
║ 持久化        │ ✅ 持久化到 checkpointer │ ❌ 单次调用有效     ║
║ 获取方式      │ runtime.state.get()     │ runtime.context     ║
║ 传入方式      │ 作为输入字典的字段       │ context= 参数       ║
║ 更新方式      │ Command(update={...})   │ 每次调用重新传入    ║
║ 跨调用保持    │ ✅ 自动保持             │ ❌ 需手动传入       ║
╚══════════════════════════════════════════════════════════════╝

关键结论：
┌─────────────────────────────────────────────────────────────┐
│ 需要跨调用保持状态 → 使用 state_schema                       │
│ 只需要单次调用上下文 → 使用 context_schema                   │
└─────────────────────────────────────────────────────────────┘
"""
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 定义持久化的 State（跨代理共享）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    class EcommerceState(AgentState):
        """电商客服状态（持久化），直接包含业务字段。"""

        current_stage: NotRequired[Literal["pre_sale", "in_sale", "after_sale"]]
        customer_id: NotRequired[str]
        order_id: NotRequired[str]
        product_id: NotRequired[str]
        issue_type: NotRequired[str]

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 售前工具
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    @tool
    def get_product_info(product_id: str) -> str:
        """获取商品信息。"""
        products = {
            "P001": {"name": "iPhone 15", "price": 5999, "stock": 100},
            "P002": {"name": "MacBook Air", "price": 7999, "stock": 50},
            "P003": {"name": "AirPods Pro", "price": 1999, "stock": 200},
        }
        return str(products.get(product_id, {"error": "商品不存在"}))

    @tool
    def calculate_discount(price: float, coupon: str) -> str:
        """计算优惠后价格。"""
        discounts = {"NEW10": 0.9, "VIP20": 0.8, "SUMMER5": 0.95}
        if coupon in discounts:
            final_price = price * discounts[coupon]
            return f"原价：{price}，优惠码：{coupon}，折后价：{final_price:.2f}"
        return "无效的优惠码"

    @tool
    def transfer_to_sales(runtime: ToolRuntime, product_info: str, product_id: str) -> Command:
        """转接到售中（下单）。"""
        from langchain.messages import ToolMessage

        # 从 runtime.state 直接获取各字段（State 是持久化的）
        current_stage = runtime.state.get("current_stage", "pre_sale")
        customer_id = runtime.state.get("customer_id")
        order_id = runtime.state.get("order_id")
        issue_type = runtime.state.get("issue_type")

        print(
            f"[状态变更前] stage={current_stage}, product_id={runtime.state.get('product_id')}, order_id={order_id}, customer_id={customer_id}, issue_type={issue_type}"
        )

        # 更新状态（状态变更后）
        print(
            f"[状态变更后] stage=in_sale, product_id={product_id}, order_id={order_id}, customer_id={customer_id}, issue_type={issue_type}"
        )

        return Command(
            update={
                # ToolMessage 用于回复 LLM（不需要传入 last_ai_message）
                "messages": [
                    ToolMessage(
                        content=f"已转接售中，用户想购买：{product_info}",
                        tool_call_id=runtime.tool_call_id,
                    )
                ],
                # 直接更新 State 字段
                "current_stage": "in_sale",
                "product_id": product_id,
            }
        )

    @tool
    def create_order(runtime: ToolRuntime, product_id: str, quantity: int) -> Command:
        """创建订单。"""
        from langchain.messages import ToolMessage

        products = {"P001": 5999, "P002": 7999, "P003": 1999}

        if product_id in products:
            total = products[product_id] * quantity
            order_id = f"ORD{hash(product_id + str(quantity)) % 10000:04d}"

            # 状态变更前
            current_stage = runtime.state.get("current_stage", "in_sale")
            customer_id = runtime.state.get("customer_id")
            issue_type = runtime.state.get("issue_type")
            print(
                f"[状态变更前] stage={current_stage}, product_id={product_id}, order_id={runtime.state.get('order_id')}, customer_id={customer_id}, issue_type={issue_type}"
            )

            # 状态变更后
            print(
                f"[状态变更后] stage={current_stage}, product_id={product_id}, order_id={order_id}, customer_id={customer_id}, issue_type={issue_type}"
            )

            # 返回 Command：更新 State + 回复 LLM
            return Command(
                update={
                    # ToolMessage 用于回复 LLM（LangChain 会自动添加到 messages）
                    "messages": [
                        ToolMessage(
                            content=f"订单创建成功：{order_id}，商品：{product_id} x{quantity}，总价：{total}",
                            tool_call_id=runtime.tool_call_id,
                        )
                    ],
                    # 同时更新 State 字段
                    "order_id": order_id,
                }
            )
        else:
            # 商品不存在，只回复 LLM（不更新 State）
            return Command(
                update={
                    "messages": [
                        ToolMessage(
                            content="商品不存在",
                            tool_call_id=runtime.tool_call_id,
                        )
                    ],
                }
            )

    @tool
    def modify_order(order_id: str, field: str, value: str) -> str:
        """修改订单信息。"""
        return f"订单 {order_id} 的 {field} 已修改为：{value}"

    @tool
    def transfer_to_after_sale(runtime: ToolRuntime, order_id: str, reason: str) -> Command:
        """转接到售后。"""
        from langchain.messages import ToolMessage

        # 从 runtime.state 直接获取各字段（State 是持久化的）
        current_stage = runtime.state.get("current_stage", "in_sale")
        customer_id = runtime.state.get("customer_id")
        existing_product_id = runtime.state.get("product_id")
        existing_issue_type = runtime.state.get("issue_type")

        print(
            f"[状态变更前] stage={current_stage}, product_id={existing_product_id}, order_id={runtime.state.get('order_id')}, customer_id={customer_id}, issue_type={existing_issue_type}"
        )

        # 更新状态（状态变更后）
        print(
            f"[状态变更后] stage=after_sale, product_id={existing_product_id}, order_id={order_id}, customer_id={customer_id}, issue_type={reason}"
        )

        return Command(
            update={
                # ToolMessage 用于回复 LLM（不需要传入 last_ai_message）
                "messages": [
                    ToolMessage(
                        content=f"已转接售后，订单 {order_id} 的{reason}问题",
                        tool_call_id=runtime.tool_call_id,
                    )
                ],
                # 直接更新 State 字段
                "current_stage": "after_sale",
                "order_id": order_id,
                "issue_type": reason,
            }
        )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 售后工具
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    @tool
    def process_return(order_id: str, reason: str) -> str:
        """处理退货申请。"""
        return f"退货申请已受理：订单={order_id}，原因={reason}，退款将在 3 个工作日内处理"

    @tool
    def track_logistics(order_id: str) -> str:
        """查询物流信息。"""
        logistics = {
            "ORD0001": {"carrier": "顺丰", "status": "运输中", "eta": "2024-04-10"},
            "ORD0002": {"carrier": "圆通", "status": "已签收", "eta": "2024-04-08"},
        }
        return str(logistics.get(order_id, {"status": "暂无物流信息"}))

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 使用 InMemorySaver 实现上下文保持
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    checkpointer = InMemorySaver()

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 多代理架构：三个阶段的代理
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 售前代理
    # 注意：不再使用 context_schema，而是通过 state_schema 定义持久化的 context
    pre_sale_agent = create_agent(
        model=model,
        tools=[get_product_info, calculate_discount, transfer_to_sales],
        system_prompt="""你是售前客服，负责：
- 介绍商品信息（使用 get_product_info）
- 计算优惠价格（使用 calculate_discount）
- 当用户表示要购买时，使用 transfer_to_sales 转接售中

当前阶段：pre_sale""",
        checkpointer=checkpointer,
        state_schema=EcommerceState,  # ← 使用 state_schema 定义持久化状态
    )

    # 售中代理
    in_sale_agent = create_agent(
        model=model,
        tools=[create_order, modify_order, transfer_to_after_sale],
        system_prompt="""你是售中客服，负责：
- 创建订单（使用 create_order）
- 修改订单信息（使用 modify_order）
- 当用户提出订单问题时，使用 transfer_to_after_sale 转接售后

当前阶段：in_sale""",
        checkpointer=checkpointer,
        state_schema=EcommerceState,  # ← 使用相同的 state_schema
    )

    # 售后代理
    after_sale_agent = create_agent(
        model=model,
        tools=[process_return, track_logistics],
        system_prompt="""你是售后客服，负责：
- 处理退货退款（使用 process_return）
- 查询物流（使用 track_logistics）

当前阶段：after_sale""",
        checkpointer=checkpointer,
        state_schema=EcommerceState,  # ← 使用相同的 state_schema
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 完整业务流程演示 - 连续对话让工具真正被调用
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    thread_id = "ecommerce-full-flow-002"
    config = {"configurable": {"thread_id": thread_id}, "callbacks": [langfuse_handler]}

    print("\n" + "=" * 70)
    print("完整业务流程：售前 → 售中 → 售后（连续对话，工具真正调用）")
    print("=" * 70)

    # 辅助函数：从 checkpointer 获取状态
    def print_context_state(label: str):
        """
        从 checkpointer 获取状态字段
        注意：State 字段存储在 checkpointer 中，会持久化
        """
        saved_state = checkpointer.get(config)
        if saved_state:
            # checkpointer.get 返回的是 Checkpoint 对象
            channel_values = None
            if hasattr(saved_state, "channel_values"):
                channel_values = saved_state.channel_values
            elif isinstance(saved_state, dict):
                channel_values = saved_state.get("channel_values", saved_state)

            if channel_values:
                stage = channel_values.get("current_stage", "未设置")
                customer_id = channel_values.get("customer_id", "未设置")
                product_id = channel_values.get("product_id", "未设置")
                order_id = channel_values.get("order_id", "未设置")
                issue_type = channel_values.get("issue_type", "未设置")
                print(
                    f"[{label}] stage={stage}, product_id={product_id}, order_id={order_id}, customer_id={customer_id}, issue_type={issue_type}"
                )
            else:
                print(f"[{label}] checkpointer 中无 channel_values")
        else:
            print(f"[{label}] checkpointer 中无保存状态")

    # 阶段 1：售前咨询 - 询问商品信息（触发 get_product_info 工具）
    print("\n--- 阶段 1.1：售前咨询 - 询问商品信息 ---")
    print("用户：你好，我想了解一下 P001 这个商品是什么？")
    print(f"[调用前] 初始 state: stage=pre_sale, customer_id=user0001, issue_type=None")

    # 重要：直接将业务字段作为 State 的初始值传入
    # State 会持久化到 checkpointer，跨调用保持
    result1 = pre_sale_agent.invoke(
        {
            "messages": [("user", "你好，我想了解一下 P001 这个商品是什么？")],
            "current_stage": "pre_sale",
            "customer_id": "user0001",
        },
        config=config,
    )
    # result 是字典 {'messages': [...]}
    print(f"售前回复：{result1['messages'][-1].content}")
    print("[工具调用] get_product_info 应该被调用")
    print_context_state("调用后")

    # 阶段 1.2：售前咨询 - 询问优惠（触发 calculate_discount 工具）
    print("\n--- 阶段 1.2：售前咨询 - 询问优惠 ---")
    print("用户：有什么优惠码可以用吗？比如 NEW10")

    result2 = pre_sale_agent.invoke(
        {"messages": [("user", "有什么优惠码可以用吗？比如 NEW10，能便宜多少？")]},
        config=config,
    )
    print(f"售前回复：{result2['messages'][-1].content}")
    print("[工具调用] calculate_discount 应该被调用")
    print_context_state("优惠查询后")

    # 阶段 1.3：售前 → 售中交接（触发 transfer_to_sales 工具）
    print("\n--- 阶段 1.3：用户表达购买意图，触发 transfer_to_sales ---")
    print("用户：好的，这个价格不错，我要买 2 个 P001")

    result3 = pre_sale_agent.invoke(
        {"messages": [("user", "好的，这个价格不错，我要买 2 个 P001，怎么下单？")]},
        config=config,
    )
    print(f"售前回复：{result3['messages'][-1].content}")
    print("[工具调用] transfer_to_sales 应该被调用")
    print_context_state("转接售中后")

    # 阶段 2：售中下单（触发 create_order 工具）
    print("\n--- 阶段 2：售中下单 - 创建订单 ---")
    print("用户：帮我创建订单")

    result4 = in_sale_agent.invoke(
        {"messages": [("user", "帮我创建订单，购买 2 个 P001")]},
        config=config,
    )
    print(f"售中回复：{result4['messages'][-1].content}")
    print("[工具调用] create_order 应该被调用")
    print_context_state("订单创建后")

    # 阶段 2.1：售中 → 售后交接（触发 transfer_to_after_sale 工具）
    print("\n--- 阶段 2.1：用户提出退货需求，触发 transfer_to_after_sale ---")
    print("用户：我改变主意了，这个订单我要退货")

    # 获取订单 ID（从上一个回复中提取）
    order_id_for_return = "ORD1234"  # 实际应该从 result4 中提取
    result5 = in_sale_agent.invoke(
        {"messages": [("user", f"我改变主意了，订单 {order_id_for_return} 我要退货，怎么办？")]},
        config=config,
    )
    print(f"售中回复：{result5['messages'][-1].content}")
    print("[工具调用] transfer_to_after_sale 应该被调用")
    print_context_state("转接售后后")

    # 阶段 3：售后处理（触发 process_return 或 track_logistics 工具）
    print("\n--- 阶段 3：售后处理退货申请 ---")
    print("用户：帮我办理退货")

    result6 = after_sale_agent.invoke(
        {"messages": [("user", f"帮我办理订单 {order_id_for_return} 的退货，原因是不想要了")]},
        config=config,
    )
    print(f"售后回复：{result6['messages'][-1].content}")
    print("[工具调用] process_return 应该被调用")
    print_context_state("退货处理后")

    # 阶段 3.1：售后物流查询（触发 track_logistics 工具）
    print("\n--- 阶段 3.1：售后物流查询 ---")
    print("用户：帮我查一下订单 ORD0001 的物流信息")

    result7 = after_sale_agent.invoke(
        {"messages": [("user", "帮我查一下订单 ORD0001 的物流信息，到哪了？")]},
        config=config,
    )
    print(f"售后回复：{result7['messages'][-1].content}")
    print("[工具调用] track_logistics 应该被调用")
    print_context_state("物流查询后")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 查看 Checkpointer 保存的完整状态
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n" + "=" * 70)
    print("上下文保持：Checkpointer 状态查看")
    print("=" * 70)

    saved_state = checkpointer.get(config)
    if saved_state:
        # 兼容不同的返回结构
        if hasattr(saved_state, "channel_values"):
            channel_values = saved_state.channel_values
        elif isinstance(saved_state, dict):
            channel_values = saved_state.get("channel_values", saved_state)
        else:
            channel_values = {}

        ctx = channel_values.get("context", None)
        print(
            f"\n当前 context 状态：stage={ctx.current_stage if ctx else 'N/A'}, order_id={ctx.order_id if ctx else 'N/A'}"
        )
        messages = channel_values.get("messages", [])
        print(f"\n已保存的对话轮数：{len(messages)}")
        print(f"Thread ID: {thread_id}")
        print("\n消息历史摘要：")
        for i, msg in enumerate(messages[-6:], 1):  # 只显示最后几条
            if hasattr(msg, "content"):
                print(f"  {i}. {msg.content[:50]}...")
            else:
                print(f"  {i}. {str(msg)[:50]}...")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 总结：手动交接 vs 自动交接
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n" + "=" * 70)
    print("总结：本示例是手动交接模式")
    print("=" * 70)
    print(
        """
⚠️ 重要区分：手动交接 vs 自动交接

┌─────────────────────────────────────────────────────────────┐
│ 本示例（手动交接）：                                         │
│                                                             │
│ result1 = pre_sale_agent.invoke(...)    # 售前              │
│ result4 = in_sale_agent.invoke(...)     # ← 外部手动切换！   │
│ result6 = after_sale_agent.invoke(...)  # ← 外部手动切换！   │
│                                                             │
│ 特点：                                                       │
│ - 三个代理是独立的图                                         │
│ - 共享 checkpointer 和 thread_id                            │
│ - State 通过 checkpointer 传递                              │
│ - 代理切换由外部代码控制（非自动）                           │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ 真正的自动交接：                                             │
│                                                             │
│ 方式1：Command(goto="agent_name")                           │
│   - 工具返回 Command，指定跳转目标                           │
│   - 需要把所有代理放在同一个图中                             │
│                                                             │
│ 方式2：多节点图 + 条件路由                                   │
│   - 构建 StateGraph，定义节点和边                           │
│   - 使用条件函数决定下一个节点                               │
│                                                             │
│ 方式3：Supervisor 模式                                       │
│   - 一个中心代理调度所有子代理                               │
│   - Supervisor 决定调用哪个子代理                           │
└─────────────────────────────────────────────────────────────┘

本示例的价值：
1. 理解 State 持久化机制（跨代理共享状态）
2. 学习 Command 更新 State 的方法
3. 了解手动交接的工作原理

真正的自动交接实现请看示例 6-8。
"""
    )

if __name__ == "__main__":
    example_5()
