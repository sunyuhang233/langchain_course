"""
Lesson 17 - 示例 4：路由策略优化
源文件: lesson17_multi_agent_router.py (example_4)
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

def example_4():
    """
    示例 4：路由策略优化

    目标：优化路由效率和准确率
    知识点：
      - 路由缓存机制
      - 置信度评估
      - 回退策略
    """
    print("\n===== 示例 4：路由策略优化 =====")

    # 路由缓存
    route_cache = {
        "如何重置密码": "account_support",
        "退款流程": "refund_agent",
        "API 文档在哪": "docs_agent",
    }

    # 置信度评估工具
    @tool
    def calculate_confidence(route: str, question: str) -> str:
        """计算路由置信度。"""
        # 模拟置信度计算
        if route in route_cache.values():
            return "HIGH(0.9)"
        if len(question) < 20:
            return "MEDIUM(0.7)"
        return "LOW(0.5)"

    @tool
    def get_fallback_route(primary: str) -> str:
        """获取回退路由。"""
        fallbacks = {
            "account_support": "general_agent",
            "refund_agent": "customer_service",
            "docs_agent": "general_agent",
            "tech_agent": "general_agent",
        }
        return fallbacks.get(primary, "general_agent")

    # 账户支持工具
    @tool
    def reset_password_guide() -> str:
        """密码重置指南。"""
        return "1. 访问登录页 2. 点击'忘记密码' 3. 输入邮箱 4. 按邮件链接重置"

    # 退款工具
    @tool
    def refund_process_info() -> str:
        """退款流程信息。"""
        return "退款流程：申请 -> 审核(1-3天) -> 原路退回"

    # 文档工具
    @tool
    def search_docs(keyword: str) -> str:
        """搜索文档。"""
        return f"找到关于 '{keyword}' 的文档..."

    # 通用代理工具
    @tool
    def general_help(question: str) -> str:
        """通用帮助。"""
        return f"已收到您的问题：{question[:30]}... 正在为您转接相关专员"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 路由器
    router_agent = create_agent(
        model=model,
        tools=[],
        system_prompt="""你是路由器，请将问题路由到对应代理：
- 密码/账户问题 -> "account_support"
- 退款/付费问题 -> "refund_agent"
- 文档/使用问题 -> "docs_agent"
- 其他问题 -> "tech_agent"

格式：ROUTE:agent_name""",
    )

    # 置信度评估器
    confidence_agent = create_agent(model=model, tools=[calculate_confidence], system_prompt="请评估路由结果的置信度。")

    # 回退策略
    fallback_agent = create_agent(model=model, tools=[get_fallback_route], system_prompt="请提供回退路由。")

    # 各领域代理
    account_agent = create_agent(
        model=model, tools=[reset_password_guide], system_prompt="你是账户支持专员，请帮助用户解决账户问题。"
    )

    refund_agent = create_agent(
        model=model, tools=[refund_process_info], system_prompt="你是退款专员，请解答退款相关问题。"
    )

    docs_agent = create_agent(model=model, tools=[search_docs], system_prompt="你是文档助手。")

    general_agent = create_agent(model=model, tools=[general_help], system_prompt="你是通用助手，请尽量帮助用户。")

    agent_map = {
        "account_support": account_agent,
        "refund_agent": refund_agent,
        "docs_agent": docs_agent,
        "tech_agent": general_agent,
    }

    # 优化路由流程
    def optimized_route(question: str):
        """带置信度和缓存的优化路由。"""
        # 1. 检查缓存
        if question in route_cache:
            print(f"[缓存命中] -> {route_cache[question]}")
            return route_cache[question]

        # 2. 路由决策
        route_result = router_agent.invoke(
            {"messages": [("user", f"请路由：{question}")]}, config={"callbacks": [langfuse_handler]}
        )
        route_text = route_result["messages"][-1].content
        route = route_text.replace("ROUTE:", "").strip()

        # 3. 置信度评估
        conf_result = confidence_agent.invoke(
            {"messages": [("user", f"评估路由 '{route}' 对问题 '{question}' 的置信度")]},
            config={"callbacks": [langfuse_handler]},
        )
        confidence = conf_result["messages"][-1].content
        print(f"[路由] -> {route}, [置信度] {confidence}")

        # 4. 低置信度时回退
        if "LOW" in confidence:
            print("[回退触发] 置信度过低，使用回退策略")
            return "general_agent"

        return route

    # 测试场景
    print("\n--- 场景 1：缓存命中 ---")
    q1 = "如何重置密码"
    print(f"用户: {q1}")
    route1 = optimized_route(q1)
    agent1 = agent_map.get(route1, general_agent)
    result1 = agent1.invoke({"messages": [("user", "请告诉我如何重置密码")]}, config={"callbacks": [langfuse_handler]})
    print(f"回复: {result1['messages'][-1].content}")

    print("\n--- 场景 2：新路由决策 ---")
    q2 = "你们的 API 支持 WebSocket 吗？"
    print(f"用户: {q2}")
    route2 = optimized_route(q2)
    agent2 = agent_map.get(route2, general_agent)
    result2 = agent2.invoke({"messages": [("user", q2)]}, config={"callbacks": [langfuse_handler]})
    print(f"回复: {result2['messages'][-1].content}")

    print("\n--- 路由优化总结 ---")
    print("1. 缓存优先：减少重复路由计算")
    print("2. 置信度评估：确保路由质量")
    print("3. 回退策略：低置信度时使用通用代理")

if __name__ == "__main__":
    example_4()
