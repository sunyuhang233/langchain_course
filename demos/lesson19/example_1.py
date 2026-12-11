"""
Lesson 19 - 示例 1：代理与自定义流程混合
源文件: lesson19_multi_agent_workflow.py (example_1)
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

def example_1():
    """
    示例 1：代理与自定义流程混合

    目标：结合 Agent 自主决策与确定性流程
    知识点：
      - 何时使用 Agent，何时使用固定流程
      - 混合架构的设计模式
      - 流程编排与 Agent 调用的衔接
    """
    print("\n===== 示例 1：代理与自定义流程混合 =====")

    # 模拟订单数据
    orders = [
        {"id": "ORD001", "product": "MacBook Pro", "amount": 12999, "status": "pending", "vip": True},
        {"id": "ORD002", "product": "iPhone 15", "amount": 5999, "status": "pending", "vip": False},
        {"id": "ORD003", "product": "AirPods", "amount": 1299, "status": "paid", "vip": True},
        {"id": "ORD004", "product": "iPad Air", "amount": 4799, "status": "pending", "vip": False},
    ]

    # ---- 确定性流程：订单审核 ----
    def review_order(order):
        """确定性审核流程：基于规则的审批"""
        result = {"order_id": order["id"], "approved": False, "reason": ""}

        # 规则 1：金额大于 10000 需人工审核
        if order["amount"] > 10000:
            result["reason"] = "大额订单，转人工审核"
            result["manual_review"] = True
            return result

        # 规则 2：VIP 用户自动通过
        if order["vip"]:
            result["approved"] = True
            result["reason"] = "VIP 用户自动审核通过"
            return result

        # 规则 3：普通用户金额 <= 5000 自动通过
        if order["amount"] <= 5000:
            result["approved"] = True
            result["reason"] = "自动审核通过"
            return result

        result["reason"] = "需要进一步验证"
        return result

    # ---- Agent 工具：处理审核后的沟通 ----
    @tool
    def get_order_info(order_id: str) -> str:
        """查询订单详细信息。"""
        for order in orders:
            if order["id"] == order_id:
                return (
                    f"订单号: {order['id']}\n"
                    f"商品: {order['product']}\n"
                    f"金额: {order['amount']} 元\n"
                    f"状态: {order['status']}\n"
                    f"VIP: {'是' if order['vip'] else '否'}"
                )
        return f"未找到订单 {order_id}"

    @tool
    def send_notification(order_id: str, message: str) -> str:
        """发送通知消息给客户。"""
        return f"[通知已发送] 订单 {order_id}: {message}"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # Agent 负责沟通解释
    agent = create_agent(
        model=model,
        tools=[get_order_info, send_notification],
        system_prompt="""你是一个订单审核助手。
- 先查询订单信息
- 根据审核结果发送通知给客户
- 审核通过：发送恭喜通过的通知
- 审核未通过：发送需要补充材料的通知
- 语气专业且友好""",
    )

    # ---- 混合执行：固定流程 + Agent 沟通 ----
    print("\n--- 开始混合工作流 ---")
    for order in orders:
        print(f"\n处理订单: {order['id']} ({order['product']})")

        # 步骤 1：确定性审核
        review_result = review_order(order)
        print(f"  审核结果: {review_result['reason']}")

        # 步骤 2：Agent 负责沟通
        if review_result["approved"]:
            result = agent.invoke(
                {"messages": [("user", f"订单 {order['id']} 审核已通过，请通知客户")]},
                config={"callbacks": [langfuse_handler]},
            )
        else:
            result = agent.invoke(
                {"messages": [("user", f"订单 {order['id']} 需要人工审核，请通知客户等待")]},
                config={"callbacks": [langfuse_handler]},
            )
        print(f"  通知结果: {result['messages'][-1].content[:80]}...")

if __name__ == "__main__":
    example_1()
