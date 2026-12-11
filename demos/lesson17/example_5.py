"""
Lesson 17 - 示例 5：综合实战 - 智能咨询系统
源文件: lesson17_multi_agent_router.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_5():
    """
    示例 5：综合实战 - 智能咨询系统

    目标：构建完整的智能咨询路由系统
    知识点：
      - 多层级路由架构
      - 动态策略选择
      - 完整业务流程
    """
    print("\n===== 示例 5：综合实战 - 智能咨询系统 =====")

    # 金融咨询工具
    @tool
    def get_stock_info(symbol: str) -> str:
        """获取股票信息。"""
        stocks = {
            "AAPL": {"name": "Apple", "price": 175.50, "change": "+1.2%"},
            "GOOGL": {"name": "Alphabet", "price": 140.25, "change": "-0.5%"},
            "MSFT": {"name": "Microsoft", "price": 420.00, "change": "+2.1%"},
        }
        return str(stocks.get(symbol, {"error": "未找到该股票"}))

    @tool
    def get_fund_info(fund_code: str) -> str:
        """获取基金信息。"""
        funds = {
            "000001": {"name": "华夏成长混合", "nav": 1.234, "daily": "+0.56%"},
            "110011": {"name": "易方达中小盘", "nav": 2.567, "daily": "-0.23%"},
        }
        return str(funds.get(fund_code, {"error": "未找到该基金"}))

    # 法律咨询工具
    @tool
    def query_law(topic: str) -> str:
        """查询法律条文。"""
        laws = {
            "劳动合同": "劳动合同法第 39 条：用人单位可解除劳动合同的情形",
            "知识产权": "著作权法保护原创作品，专利法保护发明创造",
            "消费者权益": "消费者权益保护法保障七天无理由退货权利",
        }
        return laws.get(topic, "请提供更具体的法律问题")

    # 医疗咨询工具
    @tool
    def health_advice(symptom: str) -> str:
        """健康建议（非诊断）。"""
        advices = {
            "头痛": "建议休息，多喝水，如持续请就医",
            "感冒": "多喝水，注意保暖，症状严重请就医",
            "失眠": "保持规律作息，睡前避免使用电子设备",
        }
        return advices.get(symptom, "建议咨询专业医生")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 一级路由器：领域分类
    router_agent = create_agent(
        model=model,
        tools=[],
        system_prompt="""你是智能咨询路由器，请将问题路由到对应领域：
- 股票/基金/投资 -> "ROUTE:finance"
- 法律/合同/维权 -> "ROUTE:legal"
- 健康/症状/医疗 -> "ROUTE:medical"
- 其他 -> "ROUTE:general"

只需回复 ROUTE 指令。""",
    )

    # 金融代理
    finance_agent = create_agent(
        model=model,
        tools=[get_stock_info, get_fund_info],
        system_prompt="""你是金融顾问，可以查询股票和基金信息。
请根据用户需求，查询相关金融产品信息。""",
    )

    # 法律代理
    legal_agent = create_agent(
        model=model, tools=[query_law], system_prompt="你是法律顾问，请基于法律条文回答用户问题。（免责声明：仅供参考）"
    )

    # 医疗代理
    medical_agent = create_agent(
        model=model,
        tools=[health_advice],
        system_prompt="你是健康助手，请提供一般性健康建议。（免责声明：不能替代专业医疗）",
    )

    # 通用代理
    general_agent = create_agent(
        model=model, tools=[], system_prompt="你是通用咨询助手，请尽量帮助用户或引导到正确领域。"
    )

    domain_agents = {
        "finance": finance_agent,
        "legal": legal_agent,
        "medical": medical_agent,
        "general": general_agent,
    }

    # 场景 1：金融咨询
    print("\n--- 场景 1：金融咨询 ---")
    print("用户: 帮我查一下 AAPL 这只股票的价格")
    route = router_agent.invoke(
        {"messages": [("user", "请路由：帮我查一下 AAPL 这只股票的价格")]}, config={"callbacks": [langfuse_handler]}
    )
    route_text = route["messages"][-1].content
    print(f"路由: {route_text}")

    domain = "finance"
    result = domain_agents[domain].invoke(
        {"messages": [("user", "查询 AAPL 股票信息")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result['messages'][-1].content}")

    # 场景 2：法律咨询
    print("\n--- 场景 2：法律咨询 ---")
    print("用户: 公司辞退员工需要赔偿吗？")
    route = router_agent.invoke(
        {"messages": [("user", "请路由：公司辞退员工需要赔偿吗？")]}, config={"callbacks": [langfuse_handler]}
    )
    route_text = route["messages"][-1].content
    print(f"路由: {route_text}")

    result = legal_agent.invoke(
        {"messages": [("user", "公司辞退员工需要赔偿吗？请查询相关劳动法")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result['messages'][-1].content}")

    # 场景 3：医疗咨询
    print("\n--- 场景 3：医疗咨询 ---")
    print("用户: 最近经常头痛，有什么建议吗？")
    route = router_agent.invoke(
        {"messages": [("user", "请路由：最近经常头痛，有什么建议吗？")]}, config={"callbacks": [langfuse_handler]}
    )
    route_text = route["messages"][-1].content
    print(f"路由: {route_text}")

    result = medical_agent.invoke(
        {"messages": [("user", "经常头痛，请给些健康建议")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result['messages'][-1].content}")

    print("\n--- 智能咨询系统架构总结 ---")
    print("1. 一级路由：领域分类（金融/法律/医疗/通用）")
    print("2. 各领域专属代理：拥有对应领域的工具")
    print("3. 免责声明：专业领域需添加适当免责提示")
    print("4. 可扩展：新增领域只需添加路由规则和代理")

if __name__ == "__main__":
    example_5()
