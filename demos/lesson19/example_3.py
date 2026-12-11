"""
Lesson 19 - 示例 3：条件工作流
源文件: lesson19_multi_agent_workflow.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：条件工作流

    目标：基于不同条件动态调整工作流路径
    知识点：
      - 条件分支设计
      - 动态工具选择
      - 路由模式
    """
    print("\n===== 示例 3：条件工作流 =====")

    # 模拟客服工单数据
    tickets = [
        {"id": "TK001", "type": "refund", "priority": "high", "amount": 8999, "customer": "Alice"},
        {"id": "TK002", "type": "complaint", "priority": "medium", "amount": 0, "customer": "Bob"},
        {"id": "TK003", "type": "technical", "priority": "low", "amount": 0, "customer": "Charlie"},
        {"id": "TK004", "type": "refund", "priority": "low", "amount": 299, "customer": "Diana"},
    ]

    # ---- 路由工具 ----
    @tool
    def process_refund(ticket_id: str, amount: float, priority: str) -> str:
        """处理退款工单。"""
        if amount > 5000:
            return f"[退款工单 {ticket_id}] 大额退款 ({amount}元)，已升级至财务主管审批"
        elif priority == "high":
            return f"[退款工单 {ticket_id}] 高优先级，已加入加急队列"
        else:
            return f"[退款工单 {ticket_id}] 标准退款流程已启动，预计 3 个工作日完成"

    @tool
    def process_complaint(ticket_id: str, priority: str) -> str:
        """处理投诉工单。"""
        if priority in ["high", "medium"]:
            return f"[投诉工单 {ticket_id}] 已分配专属客服，2 小时内联系客户"
        else:
            return f"[投诉工单 {ticket_id}] 已记录，将在 24 小时内处理"

    @tool
    def process_technical(ticket_id: str, priority: str) -> str:
        """处理技术工单。"""
        if priority == "high":
            return f"[技术工单 {ticket_id}] 已指派高级工程师，紧急处理中"
        else:
            return f"[技术工单 {ticket_id}] 已加入技术队列，按序处理"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[process_refund, process_complaint, process_technical],
        system_prompt="""你是一个工单路由与处理助手。
根据工单的类型调用相应的处理工具。
处理完成后，请生成一份简短的处理报告。""",
    )

    # ---- 条件工作流执行 ----
    for ticket in tickets:
        print(f"\n--- 处理工单: {ticket['id']} (类型: {ticket['type']}, 优先级: {ticket['priority']}) ---")

        # 条件路由逻辑
        if ticket["type"] == "refund":
            prompt = f"处理退款工单 {ticket['id']}，金额 {ticket['amount']} 元，优先级 {ticket['priority']}"
        elif ticket["type"] == "complaint":
            prompt = f"处理投诉工单 {ticket['id']}，优先级 {ticket['priority']}"
        elif ticket["type"] == "technical":
            prompt = f"处理技术工单 {ticket['id']}，优先级 {ticket['priority']}"
        else:
            print(f"  未知工单类型: {ticket['type']}，跳过")
            continue

        result = agent.invoke({"messages": [("user", prompt)]}, config={"callbacks": [langfuse_handler]})
        print(f"  处理结果: {result['messages'][-1].content[:100]}...")

if __name__ == "__main__":
    example_3()
