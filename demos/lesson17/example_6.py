"""
Lesson 17 - 补充示例：使用 LangGraph Send API 实现并行路由
源文件: lesson17_multi_agent_router.py (example_6)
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

def example_6():
    """
    补充示例：使用 LangGraph Send API 实现并行路由

    目标：掌握并行路由的实现方式
    知识点：
      - Send API 的用法
      - 并行执行 vs 串行执行
      - 多领域同时查询
    """
    print("\n===== 补充示例：使用 Send API 实现并行路由 =====")

    from langgraph.graph import StateGraph, START, END
    from langgraph.types import Send
    from typing import TypedDict, List, Annotated
    import operator
    from langchain.agents import create_agent
    from langchain.tools import tool

    # 定义状态
    from typing import Annotated
    import operator

    class RouterState(TypedDict):
        query: str
        parallel_results: Annotated[list, operator.add]
        final_answer: str

    # 定义专用工具
    @tool
    def query_tech_domain(topic: str) -> str:
        """查询技术领域知识库。"""
        kb = {
            "架构": "系统采用微服务架构，基于 Kubernetes 部署",
            "性能": "单实例支持 1000 并发 QPS，平均响应 < 200ms",
            "数据库": "主数据库使用 PostgreSQL，缓存使用 Redis",
        }
        return kb.get(topic, "暂无相关技术信息")

    @tool
    def query_product_domain(topic: str) -> str:
        """查询产品领域知识库。"""
        kb = {
            "功能": "产品支持实时聊天、文件处理、代码生成等功能",
            "价格": "基础版免费，专业版 ¥99/月，企业版 ¥999/月",
            "安全": "采用端到端加密，通过 ISO27001 认证",
        }
        return kb.get(topic, "暂无相关产品信息")

    @tool
    def query_ops_domain(topic: str) -> str:
        """查询运营领域知识库。"""
        kb = {
            "活动": "当前活动：新用户首月 5 折，截止 4 月 30 日",
            "公告": "系统将于 4 月 15 日凌晨 2-4 点维护",
            "反馈": "意见反馈渠道：feedback@example.com",
        }
        return kb.get(topic, "暂无相关运营信息")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建各领域代理
    tech_agent = create_agent(
        model=model,
        tools=[query_tech_domain],
        system_prompt="你是技术知识专家，请基于知识库回答用户问题。",
    )

    product_agent = create_agent(
        model=model,
        tools=[query_product_domain],
        system_prompt="你是产品知识专家，请基于知识库回答用户问题。",
    )

    ops_agent = create_agent(
        model=model,
        tools=[query_ops_domain],
        system_prompt="你是运营知识专家，请基于知识库回答用户问题。",
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 并行路由节点定义
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    from langgraph.types import Command

    def route_to_all_agents(state: RouterState):
        """
        使用 Send API 并行路由到所有领域代理。

        Send 的作用：
        - 创建多个并行执行分支
        - 每个分支调用不同的代理
        - 所有分支同时执行
        """
        return Command(
            goto=[
                Send("tech_agent_node", {"query": state["query"], "domain": "tech"}),
                Send("product_agent_node", {"query": state["query"], "domain": "product"}),
                Send("ops_agent_node", {"query": state["query"], "domain": "ops"}),
            ]
        )

    def call_tech_agent(state):
        """技术代理节点。"""
        result = tech_agent.invoke({"messages": [("user", f"技术领域：{state['query']}")]})
        return {"parallel_results": [f"[技术] {result['messages'][-1].content}"]}

    def call_product_agent(state):
        """产品代理节点。"""
        result = product_agent.invoke({"messages": [("user", f"产品领域：{state['query']}")]})
        return {"parallel_results": [f"[产品] {result['messages'][-1].content}"]}

    def call_ops_agent(state):
        """运营代理节点。"""
        result = ops_agent.invoke({"messages": [("user", f"运营领域：{state['query']}")]})
        return {"parallel_results": [f"[运营] {result['messages'][-1].content}"]}

    def aggregate_results(state: RouterState):
        """聚合所有并行结果。"""
        all_results = "\n\n".join(state.get("parallel_results", []))
        return {"final_answer": f"=== 并行查询结果汇总 ===\n\n{all_results}"}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 构建并行路由图
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    workflow = StateGraph(RouterState)

    # 添加节点
    workflow.add_node("route_to_all_agents", route_to_all_agents)
    workflow.add_node("tech_agent_node", call_tech_agent)
    workflow.add_node("product_agent_node", call_product_agent)
    workflow.add_node("ops_agent_node", call_ops_agent)
    workflow.add_node("aggregate", aggregate_results)

    # 添加边
    workflow.add_edge(START, "route_to_all_agents")
    # 注意：route_to_all_agents 返回 Command(goto=[Send(...)]) 会自动并行分发

    workflow.add_edge("tech_agent_node", "aggregate")
    workflow.add_edge("product_agent_node", "aggregate")
    workflow.add_edge("ops_agent_node", "aggregate")
    workflow.add_edge("aggregate", END)

    app = workflow.compile()

    # 执行并行路由
    print("\n--- 并行路由执行演示 ---")
    query = "你们的产品有什么功能？技术架构是什么？有什么优惠活动？"
    print(f"用户查询：{query}\n")

    result = app.invoke({"query": query})
    print(f"聚合结果:\n{result['final_answer']}")

if __name__ == "__main__":
    example_6()
