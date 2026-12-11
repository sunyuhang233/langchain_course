"""
Lesson 17 - 示例 2：多源知识库路由
源文件: lesson17_multi_agent_router.py (example_2)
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

def example_2():
    """
    示例 2：多源知识库路由

    目标：根据问题来源路由到不同知识库
    知识点：
      - 多知识库架构
      - 知识源识别
      - 跨库检索策略
    """
    print("\n===== 示例 2：多源知识库路由 =====")

    # 产品知识库
    @tool
    def query_product_knowledge(topic: str) -> str:
        """查询产品知识库。"""
        kb = {
            "功能": "产品支持实时聊天、文件处理、代码生成等功能",
            "价格": "基础版免费，专业版 ¥99/月，企业版 ¥999/月",
            "安全": "采用端到端加密，通过 ISO27001 认证",
            "集成": "支持 API 接入、Webhook、第三方插件",
        }
        for kw, info in kb.items():
            if kw in topic:
                return info
        return "暂无相关信息"

    # 技术知识库
    @tool
    def query_tech_knowledge(topic: str) -> str:
        """查询技术知识库。"""
        kb = {
            "架构": "系统采用微服务架构，基于 Kubernetes 部署",
            "性能": "单实例支持 1000 并发 QPS，平均响应 < 200ms",
            "数据库": "主数据库使用 PostgreSQL，缓存使用 Redis",
            "监控": "使用 Prometheus + Grafana 进行监控",
        }
        for kw, info in kb.items():
            if kw in topic:
                return info
        return "暂无相关信息"

    # 运营知识库
    @tool
    def query_ops_knowledge(topic: str) -> str:
        """查询运营知识库。"""
        kb = {
            "活动": "当前活动：新用户首月 5 折，截止 4 月 30 日",
            "公告": "系统将于 4 月 15 日凌晨 2-4 点维护",
            "反馈": "意见反馈渠道：feedback@example.com",
        }
        for kw, info in kb.items():
            if kw in topic:
                return info
        return "暂无相关信息"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 路由器
    router_agent = create_agent(
        model=model,
        tools=[],
        system_prompt="""你是一个知识库路由器，请将问题路由到正确的知识库：
- 产品功能/价格/安全/集成 -> "ROUTE:product"
- 系统架构/性能/数据库/监控 -> "ROUTE:tech"
- 活动/公告/运营反馈 -> "ROUTE:ops"

只需回复 ROUTE 指令。""",
    )

    # 产品知识代理
    product_agent = create_agent(
        model=model, tools=[query_product_knowledge], system_prompt="你是产品知识专家，请基于知识库回答用户问题。"
    )

    # 技术知识代理
    tech_agent = create_agent(
        model=model, tools=[query_tech_knowledge], system_prompt="你是技术知识专家，请基于知识库回答技术问题。"
    )

    # 运营知识代理
    ops_agent = create_agent(
        model=model, tools=[query_ops_knowledge], system_prompt="你是运营知识专家，请基于知识库回答运营相关问题。"
    )

    agent_map = {
        "product": product_agent,
        "tech": tech_agent,
        "ops": ops_agent,
    }

    # 测试场景
    test_cases = [
        ("产品版价格是多少？", "product"),
        ("你们系统用什么数据库？", "tech"),
        ("最近有什么优惠活动？", "ops"),
    ]

    for question, expected_route in test_cases:
        print(f"\n--- 问题: {question} ---")
        route_result = router_agent.invoke(
            {"messages": [("user", f"请路由这个问题：{question}")]}, config={"callbacks": [langfuse_handler]}
        )
        route = route_result["messages"][-1].content
        print(f"路由决定: {route} (期望: {expected_route})")

        for key, agent in agent_map.items():
            if key in route.lower():
                result = agent.invoke({"messages": [("user", question)]}, config={"callbacks": [langfuse_handler]})
                print(f"回复: {result['messages'][-1].content}")
                break

if __name__ == "__main__":
    example_2()
