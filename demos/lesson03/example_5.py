"""
Lesson 03 - 示例 5：综合实战 - 电商客服助手
源文件: lesson03_tools_advanced.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import warnings
import logging
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
warnings.filterwarnings("ignore", message=".*Pydantic serializer.*")
warnings.filterwarnings("ignore", message=".*Pre-structured output.*")
logging.getLogger("pydantic").setLevel(logging.ERROR)
from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from pydantic import BaseModel, Field
from typing import Literal
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_5():
    """
    示例 5：综合实战 - 电商客服助手

    目标：综合运用所有工具知识，创建生产级客服 Agent
    知识点：
      - 复杂工具定义（Pydantic Schema）
      - 运行时上下文访问
      - 错误处理
      - 多工具协作
    """
    print("\n===== 示例 5：综合实战 - 电商客服助手 =====")

    # 定义用户上下文
    @dataclass
    class CustomerContext:
        """客户上下文信息。"""

        customer_id: str
        order_id: str

    # 定义查询 Schema
    class OrderQuery(BaseModel):
        """订单查询参数。"""

        order_id: str = Field(description="订单编号")

    class ProductQuery(BaseModel):
        """商品查询参数。"""

        product_name: str = Field(description="商品名称或关键词")
        max_price: float = Field(default=9999, description="最高价格")

    # 工具 1：订单查询
    @tool(args_schema=OrderQuery)
    def query_order(order_id: str, runtime: ToolRuntime[CustomerContext]) -> str:
        """
        查询订单状态和物流信息。

        参数:
            order_id: 订单编号

        返回:
            订单详细信息
        """
        # 模拟订单数据库
        orders_db = {
            "ORD001": {
                "status": "已发货",
                "product": "iPhone 15 Pro",
                "price": 7999,
                "logistics": "顺丰快递 SF1234567890",
                "estimated_delivery": "2024-01-15",
            },
            "ORD002": {
                "status": "处理中",
                "product": "MacBook Air M3",
                "price": 9999,
                "logistics": "待发货",
                "estimated_delivery": "2024-01-18",
            },
        }

        order = orders_db.get(order_id)
        if not order:
            return f"未找到订单 {order_id}"

        return (
            f"订单 {order_id} 详情:\n"
            f"  - 商品: {order['product']}\n"
            f"  - 价格: ¥{order['price']}\n"
            f"  - 状态: {order['status']}\n"
            f"  - 物流: {order['logistics']}\n"
            f"  - 预计送达: {order['estimated_delivery']}"
        )

    # 工具 2：商品搜索
    @tool(args_schema=ProductQuery)
    def search_products(product_name: str, max_price: float = 9999) -> str:
        """
        搜索商品。

        参数:
            product_name: 商品名称或关键词
            max_price: 最高价格限制

        返回:
            商品列表
        """
        products_db = [
            {"name": "iPhone 15 Pro", "price": 7999, "stock": 100, "rating": 4.8},
            {"name": "iPhone 15", "price": 5999, "stock": 200, "rating": 4.7},
            {"name": "MacBook Air M3", "price": 9999, "stock": 50, "rating": 4.9},
            {"name": "AirPods Pro", "price": 1999, "stock": 500, "rating": 4.6},
            {"name": "iPad Air", "price": 4999, "stock": 150, "rating": 4.7},
        ]

        # 过滤商品
        results = [p for p in products_db if product_name.lower() in p["name"].lower() and p["price"] <= max_price]

        if not results:
            return f"未找到符合条件的商品"

        output = "搜索结果:\n"
        for p in results:
            output += f"- {p['name']}: ¥{p['price']} " f"(库存: {p['stock']}, 评分: {p['rating']})\n"

        return output

    # 工具 3：售后服务
    @tool
    def process_return(order_id: str, reason: str, runtime: ToolRuntime[CustomerContext]) -> str:
        """
        处理退货申请。

        参数:
            order_id: 订单编号
            reason: 退货原因

        返回:
            退货处理结果
        """
        # 模拟退货政策检查
        return_policy = {
            "ORD001": {"eligible": True, "deadline": "2024-01-20"},
            "ORD002": {"eligible": False, "reason": "订单尚未发货"},
        }

        policy = return_policy.get(order_id)
        if not policy:
            return f"未找到订单 {order_id}"

        if policy["eligible"]:
            return (
                f"退货申请已受理！\n"
                f"  - 订单: {order_id}\n"
                f"  - 原因: {reason}\n"
                f"  - 退货截止日期: {policy['deadline']}\n"
                f"  - 退款将在收到商品后 3-5 个工作日内处理"
            )
        else:
            return f"抱歉，该订单暂不符合退货条件。\n" f"  - 原因: {policy['reason']}\n" f"如有问题，请联系客服"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3, max_tokens=600)

    # 创建电商客服 Agent
    agent = create_agent(
        model=model,
        tools=[query_order, search_products, process_return],
        system_prompt="""你是一个专业的电商客服助手，可以：
- 查询订单状态和物流信息
- 搜索商品并提供购买建议
- 处理退货申请

请礼貌、专业地回答用户问题，并提供详细的解决方案。""",
        context_schema=CustomerContext,
    )

    # # 测试场景 1：查询订单
    print("\n--- 测试 1：查询订单 ---")
    result1 = agent.invoke(
        {"messages": [("user", "帮我查一下订单 ORD001 的物流")]},
        config={"callbacks": [langfuse_handler]},
        context=CustomerContext(customer_id="C001", order_id="ORD001"),
    )
    print(f"用户: 帮我查一下订单 ORD001 的物流")
    print(f"AI: {result1['messages'][-1].content}")

    # 测试场景 2：搜索商品
    print("\n--- 测试 2：搜索商品 ---")
    result2 = agent.invoke(
        {"messages": [("user", "我想买 iPhone，有什么推荐？")]},
        config={"callbacks": [langfuse_handler]},
        context=CustomerContext(customer_id="C001", order_id="ORD001"),
    )
    print(f"用户: 我想买 iPhone，有什么推荐？")
    print(f"AI: {result2['messages'][-1].content}")

    # 测试场景 3：退货处理
    print("\n--- 测试 3：退货处理 ---")
    result3 = agent.invoke(
        {"messages": [("user", "我要退货，订单 ORD001，因为不想要了")]},
        config={"callbacks": [langfuse_handler]},
        context=CustomerContext(customer_id="C001", order_id="ORD001"),
    )
    print(f"用户: 我要退货，订单 ORD001，因为不想要了")
    print(f"AI: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
