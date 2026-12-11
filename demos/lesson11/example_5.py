"""
Lesson 11 - 示例 5：综合实战 - 客服路由系统
源文件: lesson11_langgraph_basics.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from typing import TypedDict, Annotated, List
import operator
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_5():
    """
    示例 5：综合实战 - 客服路由系统

    目标：创建完整的客服路由图
    知识点：
      - 复杂图结构
      - 多条件路由
      - 节点组合
      - 生产级实现
    """
    print("\n===== 示例 5：综合实战 - 客服路由系统 =====")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    class CustomerState(MessagesState):
        category: str

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：通过继承 MessagesState 添加自定义字段
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # MessagesState 已经包含 messages 字段（带 add_messages Reducer）。
    # 通过继承，我们可以添加自定义字段：
    #
    #   class CustomerState(MessagesState):
    #       category: str
    #
    # 规则：
    #   - 继承的字段（messages）保留原有的 Reducer 行为
    #   - 新字段（category）不需要 Annotated → 直接替换旧值
    #   - 如果新字段也需要追加语义，手动加 Annotated：
    #       scores: Annotated[list, operator.add]
    #
    # 这是 LangGraph 推荐的扩展状态的方式。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 分类节点
    def classify_request(state: CustomerState) -> dict:
        """分类用户请求。"""
        last_msg = state["messages"][-1].content.lower()

        if "订单" in last_msg or "物流" in last_msg:
            category = "order"
        elif "退款" in last_msg or "退货" in last_msg:
            category = "refund"
        else:
            category = "general"

        print(f"[分类节点] 类别: {category}")
        return {"category": category}

    # 订单处理节点
    def handle_order(state: CustomerState) -> dict:
        """处理订单查询。"""
        response = AIMessage("您好！关于订单查询，请提供订单号，我将为您查询物流信息。")
        print("[订单节点] 处理订单查询")
        return {"messages": [response]}

    # 退款处理节点
    def handle_refund(state: CustomerState) -> dict:
        """处理退款请求。"""
        response = AIMessage("您好！关于退款，请告知您的订单号和退款原因。")
        print("[退款节点] 处理退款请求")
        return {"messages": [response]}

    # 通用处理节点
    def handle_general(state: CustomerState) -> dict:
        """通用处理。"""
        print("[通用节点] 调用 LLM...")
        response = model.invoke(state["messages"])
        return {"messages": [response]}

    # 路由函数
    def route_by_category(state: CustomerState) -> str:
        """根据分类路由。"""
        return state["category"]

    # 构建图
    builder = StateGraph(CustomerState)

    builder.add_node("classify", classify_request)
    builder.add_node("order", handle_order)
    builder.add_node("refund", handle_refund)
    builder.add_node("general", handle_general)

    builder.add_edge(START, "classify")

    builder.add_conditional_edges(
        "classify", route_by_category, {"order": "order", "refund": "refund", "general": "general"}
    )

    builder.add_edge("order", END)
    builder.add_edge("refund", END)
    builder.add_edge("general", END)

    graph = builder.compile()

    # 测试
    print("\n--- 测试 1：订单查询 ---")
    result1 = graph.invoke({"messages": [HumanMessage("我的订单到哪了？")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：退款请求 ---")
    result2 = graph.invoke({"messages": [HumanMessage("我要申请退款")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result2['messages'][-1].content}")

    print("\n--- 测试 3：通用咨询 ---")
    result3 = graph.invoke(
        {"messages": [HumanMessage("你们的产品有哪些优势？")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"AI: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
