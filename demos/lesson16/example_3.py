"""
Lesson 16 - 示例 3：代理状态转换
源文件: lesson16_multi_agent_handoffs.py (example_3)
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

def example_3():
    """
    示例 3：代理状态转换

    目标：掌握代理之间的状态传递
    知识点：
      - 状态上下文构建
      - 交接记录追踪
      - 多代理共享状态
    """
    print("\n===== 示例 3：代理状态转换 =====")

    # 接单代理
    @tool
    def create_ticket(category: str, description: str) -> str:
        """创建工单。"""
        import hashlib

        ticket_id = "TK-" + hashlib.md5(f"{category}{description}".encode()).hexdigest()[:6].upper()
        return f"工单已创建：ID={ticket_id}，类别={category}，状态=待处理"

    # 处理代理
    @tool
    def get_ticket_info(ticket_id: str) -> str:
        """获取工单信息。"""
        return f"工单 {ticket_id}：状态=处理中，优先级=中"

    @tool
    def update_ticket_status(ticket_id: str, status: str) -> str:
        """更新工单状态。"""
        return f"工单 {ticket_id} 状态已更新为：{status}"

    # 审核代理
    @tool
    def review_ticket(ticket_id: str) -> str:
        """审核工单处理结果。"""
        return f"工单 {ticket_id} 审核通过，可以关闭"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 接单代理
    intake_agent = create_agent(
        model=model, tools=[create_ticket], system_prompt="你是工单接收代理，负责创建新工单并分类。"
    )

    # 处理代理
    handler_agent = create_agent(
        model=model,
        tools=[get_ticket_info, update_ticket_status],
        system_prompt="你是工单处理代理，负责处理工单并更新状态。",
    )

    # 审核代理
    reviewer_agent = create_agent(
        model=model, tools=[review_ticket], system_prompt="你是工单审核代理，负责审核处理结果。"
    )

    # 完整工作流
    print("\n--- 步骤 1：接单代理创建工单 ---")
    user_request = "我的账户无法登录，提示密码错误，但我确认密码正确"
    print(f"用户: {user_request}")

    intake_result = intake_agent.invoke(
        {"messages": [("user", f"请为用户创建工单：{user_request}")]}, config={"callbacks": [langfuse_handler]}
    )
    intake_response = intake_result["messages"][-1].content
    print(f"接单回复: {intake_response}")

    # 从回复中提取工单 ID（模拟）
    ticket_id = "TK-A1B2C3"
    context = f"工单 {ticket_id} 已创建，用户问题：{user_request}"

    print("\n--- 步骤 2：处理代理处理工单 ---")
    print(f"[状态传递] 工单信息: {context}")

    handler_result = handler_agent.invoke(
        {"messages": [("user", f"请处理工单：{ticket_id}，用户无法登录")]}, config={"callbacks": [langfuse_handler]}
    )
    handler_response = handler_result["messages"][-1].content
    print(f"处理回复: {handler_response}")

    print("\n--- 步骤 3：审核代理审核工单 ---")
    print("[状态传递] 工单已处理完毕，等待审核")

    reviewer_result = reviewer_agent.invoke(
        {"messages": [("user", f"请审核工单 {ticket_id} 的处理结果")]}, config={"callbacks": [langfuse_handler]}
    )
    reviewer_response = reviewer_result["messages"][-1].content
    print(f"审核回复: {reviewer_response}")

    print("\n--- 完整交接记录 ---")
    print(f"1. 接单 -> 处理：创建工单 {ticket_id}")
    print(f"2. 处理 -> 审核：问题已解决（密码重置）")
    print(f"3. 审核 -> 关闭：审核通过")

if __name__ == "__main__":
    example_3()
