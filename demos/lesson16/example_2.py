"""
Lesson 16 - 示例 2：客户支持工作流（多级支持）
源文件: lesson16_multi_agent_handoffs.py (example_2)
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

def example_2():
    """
    示例 2：客户支持工作流（多级支持）

    目标：实现三级客户支持体系
    知识点：
      - 一级支持：基础问题（FAQ）
      - 二级支持：复杂问题（订单异常）
      - 三级支持：专家支持（投诉处理）
      - 逐级升级机制
    """
    print("\n===== 示例 2：客户支持工作流（多级支持） =====")

    # 一级支持工具
    @tool
    def get_faq_answer(question_type: str) -> str:
        """获取常见问题解答。"""
        faqs = {
            "发货时间": "一般下单后 24-48 小时内发货",
            "支付方式": "支持支付宝、微信、银行卡",
            "退换货政策": "7 天无理由退换货",
            "运费": "满 99 元包邮，否则收取 10 元运费",
        }
        return faqs.get(question_type, "请拨打客服热线咨询")

    # 二级支持工具
    @tool
    def investigate_order_issue(order_id: str) -> str:
        """深入调查订单问题。"""
        issues = {
            "ORD100": "商品库存不足，预计 3 天后补货",
            "ORD101": "物流信息更新延迟，已联系快递公司",
            "ORD102": "支付成功但订单未生成，正在核实",
        }
        return issues.get(order_id, "订单状态正常")

    @tool
    def apply_compensation(order_id: str, amount: float) -> str:
        """申请补偿金。"""
        if amount <= 50:
            return f"已为订单 {order_id} 申请 {amount} 元补偿，1-3 个工作日到账"
        return f"补偿金额超过限额，需要上级审批"

    # 三级支持工具
    @tool
    def escalate_complaint(complaint_type: str, details: str) -> str:
        """升级投诉到专家处理。"""
        return f"投诉已升级：类型={complaint_type}，详情={details}，将在 24 小时内联系您"

    @tool
    def get_manager_approval(action: str) -> str:
        """获取主管审批。"""
        return f"主管已批准：{action}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 一级代理
    tier1_agent = create_agent(
        model=model,
        tools=[get_faq_answer],
        system_prompt="""你是一级客服支持，负责回答常见问题。
如果问题超出 FAQ 范围，请说明需要进一步调查。""",
    )

    # 二级代理
    tier2_agent = create_agent(
        model=model,
        tools=[investigate_order_issue, apply_compensation],
        system_prompt="""你是二级客服支持，负责调查订单问题和申请补偿。
如果用户表示强烈不满或要求主管介入，请升级到三级支持。""",
    )

    # 三级代理
    tier3_agent = create_agent(
        model=model,
        tools=[escalate_complaint, get_manager_approval],
        system_prompt="""你是专家支持，负责处理投诉和审批特殊请求。
请认真处理每个升级案例，给出专业回复。""",
    )

    # 定义路由逻辑
    def route_to_tier(question: str) -> str:
        """
        根据问题复杂度路由到对应级别。

        使用场景：
        --------
        1. 用户咨询发货时间、支付方式、退换货政策、运费等基础问题 → tier1
           例："多久发货？"、"支持哪些支付方式？"、"运费多少？"

        2. 用户反馈订单异常、物流延迟、需要补偿等复杂问题 → tier2
           例："订单 ORD101 物流信息不更新"、"能申请补偿吗？"、"订单状态异常"

        3. 用户投诉客服态度、要求主管介入、表达强烈不满等升级问题 → tier3
           例："我要投诉"、"叫你们主管出来"、"客服态度太差了"

        路由规则设计原则：
        ----------------
        - 关键词匹配：根据问题中的关键词判断复杂度
        - 逐级升级：tier1 → tier2 → tier3，复杂度递增
        - 默认保守：无法明确分类时路由到最高级别（tier3），确保问题得到重视
        """
        if any(kw in question for kw in ["发货", "支付", "退换货", "运费"]):
            return "tier1"
        elif any(kw in question for kw in ["订单", "补偿", "异常", "延迟"]):
            return "tier2"
        else:
            return "tier3"

    # 使用 route_to_tier 路由到对应代理并处理
    def handle_question_with_routing(question: str):
        """使用路由函数将问题分发到对应级别的代理处理。"""
        tier = route_to_tier(question)
        print(f"路由结果: {tier}")

        if tier == "tier1":
            result = tier1_agent.invoke({"messages": [("user", question)]}, config={"callbacks": [langfuse_handler]})
        elif tier == "tier2":
            result = tier2_agent.invoke({"messages": [("user", question)]}, config={"callbacks": [langfuse_handler]})
        else:
            result = tier3_agent.invoke({"messages": [("user", question)]}, config={"callbacks": [langfuse_handler]})
        return result["messages"][-1].content

    # 测试场景 - 使用路由函数自动分发
    print("\n--- 场景 1: 一级支持 - 常见问题（自动路由） ---")
    print("用户: 你们的发货时间是多久？")
    response1 = handle_question_with_routing("你们的发货时间是多久？")
    print(f"回复: {response1}")

    print("\n--- 场景 2: 二级支持 - 订单问题（自动路由） ---")
    print("用户: 我的订单 ORD101 物流信息一直不更新")
    response2 = handle_question_with_routing("我的订单 ORD101 物流信息一直不更新，能帮我查一下吗？")
    print(f"回复: {response2}")

    print("\n--- 场景 3: 三级支持 - 投诉升级（自动路由） ---")
    print("用户: 我要投诉，你们的客服态度太差了！")
    response3 = handle_question_with_routing("我要投诉，你们的客服态度太差了！要求主管出来处理！")
    print(f"回复: {response3}")

    print("\n--- 场景 4: 默认路由 - 未知问题自动升级到最高级 ---")
    print("用户: 你们公司的 CEO 是谁？我想和你们老板谈谈")
    response4 = handle_question_with_routing("你们公司的 CEO 是谁？我想和你们老板谈谈")
    print(f"回复: {response4}")

if __name__ == "__main__":
    example_2()
