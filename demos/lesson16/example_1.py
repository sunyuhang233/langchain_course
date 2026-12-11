"""
Lesson 16 - 示例 1：基础代理交接（客服转技术）
源文件: lesson16_multi_agent_handoffs.py (example_1)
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

def example_1():
    """
    示例 1：基础代理交接（客服转技术）

    目标：理解代理交接的基本概念
    知识点：
      - 客服代理与技术代理的职责分离
      - 交接条件的判断逻辑
      - 交接时的上下文传递
    """
    print("\n===== 示例 1：基础代理交接（客服转技术） =====")

    # 定义客服工具
    @tool
    def check_order_status(order_id: str) -> str:
        """查询订单状态。"""
        orders = {
            "ORD001": {"status": "已发货", "date": "2024-04-01"},
            "ORD002": {"status": "处理中", "date": "2024-04-05"},
            "ORD003": {"status": "已完成", "date": "2024-03-28"},
        }
        return str(orders.get(order_id, {"status": "订单不存在"}))

    @tool
    def check_refund_status(order_id: str) -> str:
        """查询退款状态。"""
        refunds = {
            "ORD001": {"status": "退款中", "amount": 199.00},
            "ORD002": {"status": "无退款记录"},
        }
        return str(refunds.get(order_id, {"status": "无退款记录"}))

    # 定义技术工具
    @tool
    def diagnose_connection_issue(error_code: str) -> str:
        """诊断连接问题。"""
        errors = {
            "E001": "网络超时，建议检查防火墙设置",
            "E002": "DNS 解析失败，建议更换 DNS 服务器",
            "E003": "SSL 证书过期，请更新证书",
        }
        return errors.get(error_code, "未知错误，请提供详细信息")

    @tool
    def reset_account_settings(user_id: str) -> str:
        """重置账户设置。"""
        return f"用户 {user_id} 的账户设置已重置为默认值"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建客服代理
    customer_service_agent = create_agent(
        model=model,
        tools=[check_order_status, check_refund_status],
        system_prompt="""你是客服代理，负责处理订单查询、退款等常规问题。
如果用户遇到技术故障（如连接错误、系统崩溃、SSL 问题等），
请回复："需要转交技术团队处理"，并说明具体技术问题。""",
    )

    # 创建技术代理
    tech_support_agent = create_agent(
        model=model,
        tools=[diagnose_connection_issue, reset_account_settings],
        system_prompt="""你是技术支持代理，负责处理技术故障和系统问题。
请根据错误代码诊断问题，并提供解决方案。
如果问题已解决，请回复处理结果。""",
    )

    # 场景 1：客服可直接处理
    print("\n--- 场景 1：客服处理订单查询 ---")
    print("用户: 我的订单 ORD001 到哪了？")
    result1 = customer_service_agent.invoke(
        {"messages": [("user", "我的订单 ORD001 到哪了？")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"客服回复: {result1['messages'][-1].content}")

    # 场景 2：需要交接给技术
    print("\n--- 场景 2：交接给技术团队 ---")
    print("用户: 我登录时遇到错误 E001，一直连不上服务器")
    cs_result = customer_service_agent.invoke(
        {"messages": [("user", "我登录时遇到错误 E001，一直连不上服务器")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"客服回复: {cs_result['messages'][-1].content}")

    # 交接给技术代理
    print("\n[交接触发] 转交技术团队处理...")
    tech_result = tech_support_agent.invoke(
        {"messages": [("user", "用户遇到错误 E001：登录时连接服务器失败，请诊断并提供解决方案")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"技术回复: {tech_result['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
