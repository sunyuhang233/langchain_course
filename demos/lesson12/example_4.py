"""
Lesson 12 - 示例 4：综合实战 - 审批工作流
源文件: lesson12_langgraph_advanced.py (example_4)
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

def example_4():
    """
    示例 4：综合实战 - 审批工作流

    目标：创建完整的审批工作流系统
    知识点：
      - 多阶段审批
      - 条件分支
      - interrupt() 实现人工审核
      - Command(resume=...) 恢复执行
    """
    print("\n===== 示例 4：综合实战 - 审批工作流 =====")

    class ApprovalState(TypedDict):
        request: str
        amount: int
        approval_status: str
        final_decision: str

    def submit_request(state: ApprovalState) -> dict:
        """提交申请。"""
        print(f"[提交] 收到申请: {state['request']}, 金额: ¥{state['amount']:,}")
        return {"approval_status": "已提交"}

    def manager_review(state: ApprovalState) -> Command:
        """经理审核 - 自动审核。"""
        amount = state["amount"]
        if amount <= 1000:
            print("[经理审核] 金额较小，自动通过")
            return {"approval_status": "经理审核通过"}
        else:
            print("[经理审核] 金额较大，需要总监审核")
            return Command(goto="director_review")
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # Command 完整用法说明
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # Command 是 LangGraph 的控制流原语，用于控制图的执行流程。
        #
        # 1. Command(resume=value) - 恢复中断（用于 invoke 输入）
        #    ┌─────────────────────────────────────────────┐
        #    │ graph.invoke(Command(resume=True), config)  │
        #    │                                             │
        #    │ 作用：恢复被 interrupt() 暂停的执行         │
        #    │ resume 值成为 interrupt() 的返回值           │
        #    │ 必须使用相同的 thread_id                    │
        #    └─────────────────────────────────────────────┘
        #
        # 2. Command(goto="node_name") - 节点路由（用于节点内返回）
        #    ┌─────────────────────────────────────────────┐
        #    │ def my_node(state):                         │
        #    │     if condition:                           │
        #    │         return Command(goto="node_a")       │
        #    │     else:                                   │
        #    │         return Command(goto="node_b")       │
        #    │                                             │
        #    │ 作用：动态路由到指定节点                     │
        #    │ 替代静态条件边，更灵活                       │
        #    └─────────────────────────────────────────────┘
        #
        # 3. Command(update={"field": value}) - 更新状态（用于节点内返回）
        #    ┌─────────────────────────────────────────────┐
        #    │ def my_node(state):                         │
        #    │     return Command(update={"status": "ok"}) │
        #    │                                             │
        #    │ 作用：更新状态但不移动到下一节点             │
        #    │ 等价于 return {"status": "ok"}              │
        #    │ 通常与 goto 或 resume 配合使用               │
        #    └─────────────────────────────────────────────┘
        #
        # 4. Command(goto="node", update={"field": value}) - 组合用法
        #    ┌─────────────────────────────────────────────┐
        #    │ def my_node(state):                         │
        #    │     return Command(                         │
        #    │         goto="next_node",                   │
        #    │         update={"status": "done"}           │
        #    │     )                                       │
        #    │                                             │
        #    │ 作用：更新状态并路由到指定节点               │
        #    └─────────────────────────────────────────────┘
        #
        # 5. Command(resume=value, update={"field": value}) - 恢复并更新
        #    ┌─────────────────────────────────────────────┐
        #    │ graph.invoke(                               │
        #    │     Command(resume=True, update={"k": "v"}),│
        #    │     config=config                           │
        #    │ )                                           │
        #    │                                             │
        #    │ 作用：恢复执行并同时更新状态                 │
        #    └─────────────────────────────────────────────┘
        #
        # ┌─────────────────────────────────────────────────┐
        # │ 使用场景区分                                     │
        # ├─────────────────────────────────────────────────┤
        # │ invoke 输入：只能用 Command(resume=...)         │
        # │ 节点返回：可以用 Command(goto=...) / update=... │
        # │ 不能混用：不要把 Command(update=...) 传给 invoke │
        # └─────────────────────────────────────────────────┘
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def director_review(state: ApprovalState):
        """总监审核 - 使用 interrupt() 实现人工审核。"""
        print("[总监审核] 等待人工审核...")

        # interrupt() 暂停，等待人工决策
        decision = interrupt(
            {
                "question": "请审核此申请",
                "request": state["request"],
                "amount": state["amount"],
            }
        )

        # decision 是 Command(resume=...) 传入的值
        if decision:
            print("[总监审核] 审核通过")
            return {"approval_status": "总监审核通过"}
        else:
            print("[总监审核] 审核拒绝")
            return {"approval_status": "总监审核拒绝"}

    def final_decision(state: ApprovalState) -> dict:
        """最终决定。"""
        status = state["approval_status"]
        if "拒绝" in status:
            decision = "申请被拒绝"
        else:
            decision = "申请已批准"

        print(f"[最终决定] {decision}")
        return {"final_decision": decision}

    # 构建图
    builder = StateGraph(ApprovalState)

    builder.add_node("submit", submit_request)
    builder.add_node("manager_review", manager_review)
    builder.add_node("director_review", director_review)
    builder.add_node("final_decision", final_decision)

    builder.add_edge(START, "submit")
    builder.add_edge("submit", "manager_review")
    builder.add_edge("manager_review", "final_decision")
    builder.add_edge("director_review", "final_decision")
    builder.add_edge("final_decision", END)

    checkpointer = InMemorySaver()
    graph = builder.compile(checkpointer=checkpointer)

    # 测试 1：小额申请（经理自动通过）
    print("\n" + "=" * 60)
    print("【测试 1：小额申请（¥800）- 经理自动通过】")
    print("=" * 60)

    config1 = {"configurable": {"thread_id": "approval_001"}, "callbacks": [langfuse_handler]}
    result1 = graph.invoke(
        {"request": "购买办公用品", "amount": 800, "approval_status": "", "final_decision": ""}, config1
    )
    print(f"结果: {result1['final_decision']}")

    # 测试 2：大额申请（需要总监人工审核）
    print("\n" + "=" * 60)
    print("【测试 2：大额申请（¥5000）- 需要总监审核】")
    print("=" * 60)

    config2 = {"configurable": {"thread_id": "approval_002"}, "callbacks": [langfuse_handler]}

    # 首次执行：执行到 director_review 节点时命中 interrupt()
    print("\n--- 步骤 1：提交申请 ---")
    result2 = graph.invoke(
        {"request": "购买设备", "amount": 5000, "approval_status": "", "final_decision": ""}, config2
    )

    # 检查是否中断
    if result2.get("__interrupt__"):
        interrupt_info = result2["__interrupt__"][0].value
        print(f"\n📋 中断信息:")
        print(f"  申请内容: {interrupt_info['request']}")
        print(f"  金额: ¥{interrupt_info['amount']:,}")
        print(f"  问题: {interrupt_info['question']}")

        # 模拟人工审核
        print("\n--- 步骤 2：总监审核 ---")
        confirm = input("是否批准？(y/n, 默认 y): ").strip().lower()
        approved = confirm == "" or confirm == "y"

        if approved:
            print("✅ 总监审核：通过")
        else:
            print("❌ 总监审核：拒绝")

        # 使用 Command(resume=...) 恢复执行
        print("\n--- 步骤 3：继续执行 ---")
        result2 = graph.invoke(Command(resume=approved), config=config2)
        print(f"结果: {result2['final_decision']}")
    else:
        print("未命中中断，直接完成")
        print(f"结果: {result2['final_decision']}")

if __name__ == "__main__":
    example_4()
