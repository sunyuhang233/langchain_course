"""
Lesson 12 - 示例 3：中断机制 - 人工审核
源文件: lesson12_langgraph_advanced.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt
from typing import TypedDict, Annotated, List
import operator
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：中断机制 - 人工审核

    目标：掌握 interrupt() 函数实现 Human-in-the-Loop
    知识点：
      - interrupt() 函数（动态中断）
      - Command(resume=...) 恢复执行 
      - 人工审核交互（通过/不通过两种情况）
    """
    print("\n===== 示例 3：中断机制 - 人工审核 =====")

    class ReviewState(TypedDict):
        action_details: str
        status: str

    def approval_node(state: ReviewState):
        """审核节点 - 使用 interrupt() 暂停等待人工决策。"""
        # interrupt() 会暂停执行，payload 会返回给调用方
        decision = interrupt(
            {
                "question": "审批此操作？",
                "details": state["action_details"],
            }
        )
        print(f"拿到审核结果{decision}")
        # 根据审核结果路由到不同节点
        if decision:
            return Command(goto="approve")
        else:
            return Command(goto="reject")

    def approve_node(state: ReviewState) -> dict:
        """审批通过节点。"""
        print("✅ 审批通过")
        return {"status": "已批准"}

    def reject_node(state: ReviewState) -> dict:
        """审批拒绝节点。"""
        print("❌ 审批拒绝")
        return {"status": "已拒绝"}

    # 构建图
    builder = StateGraph(ReviewState)
    builder.add_node("approval", approval_node)
    builder.add_node("approve", approve_node)
    builder.add_node("reject", reject_node)

    builder.add_edge(START, "approval")
    builder.add_edge("approve", END)
    builder.add_edge("reject", END)

    checkpointer = InMemorySaver()
    graph = builder.compile(checkpointer=checkpointer)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # interrupt() 用法
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. interrupt() 在节点内调用，实现动态暂停
    # 2. 首次 invoke 会命中中断并返回，result["__interrupt__"] 包含 payload
    # 3. 使用 Command(resume=value) 恢复执行，value 成为 interrupt() 的返回值
    # 4. 必须使用相同的 thread_id
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 情况 1：审批通过
    print("\n" + "=" * 60)
    print("【情况 1：审批通过】")
    print("=" * 60)

    config1 = {"configurable": {"thread_id": "review_pass_001"}, "callbacks": [langfuse_handler]}

    # 首次执行：命中 interrupt() 并暂停
    print("\n--- 步骤 1：提交审批 ---")
    result1 = graph.invoke(
        {"action_details": "申请购买办公用品 ¥500", "status": "待审批"},
        config=config1,
    )
    print(f"中断信息: {result1}")

    # 模拟人工审批
    print("\n--- 步骤 2：人工审批 ---")
    print("📋 申请内容: 申请购买办公用品 ¥500")
    confirm = input("是否批准？(y/n, 默认 y): ").strip().lower()
    approved = confirm == "" or confirm == "y"

    if approved:
        print("✅ 人工审批：通过")
    else:
        print("❌ 人工审批：拒绝")

    # 使用 Command(resume=...) 恢复执行
    print("\n--- 步骤 3：继续执行 ---")
    result1 = graph.invoke(Command(resume=approved), config=config1)
    print(f"最终结果: {result1['status']}")

    #    首次 invoke:
    #   graph.invoke(input, config)
    #     ↓
    #   interrupt("是否批准？")
    #     ↓
    #   返回 result["__interrupt__"]

    # 恢复执行:
    #   graph.invoke(Command(resume=你的决定值), config)
    #     ↓
    #   interrupt() 返回你的决定值
    #     ↓
    #   节点继续执行

    # 情况 2：审批拒绝
    print("\n" + "=" * 60)
    print("【情况 2：审批拒绝】")
    print("=" * 60)

    config2 = {"configurable": {"thread_id": "review_reject_001"}, "callbacks": [langfuse_handler]}

    # 首次执行：命中 interrupt() 并暂停
    print("\n--- 步骤 1：提交审批 ---")
    result2 = graph.invoke(
        {"action_details": "申请购买高端设备 ¥50000", "status": "待审批"},
        config=config2,
    )
    print(f"中断信息: {result2.get('__interrupt__')}")

    # 模拟人工审批
    print("\n--- 步骤 2：人工审批 ---")
    print("📋 申请内容: 申请购买高端设备 ¥50000")
    confirm2 = input("是否批准？(y/n, 默认 n): ").strip().lower()
    approved2 = confirm2 == "y"

    if approved2:
        print("✅ 人工审批：通过")
    else:
        print("❌ 人工审批：拒绝")

    # 使用 Command(resume=...) 恢复执行
    print("\n--- 步骤 3：继续执行 ---")
    result2 = graph.invoke(Command(resume=approved2), config=config2)
    print(f"最终结果: {result2['status']}")

if __name__ == "__main__":
    example_3()
