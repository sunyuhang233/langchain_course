"""
Lesson 17 - 示例 1：基础路由器（按问题类型路由）
源文件: lesson17_multi_agent_router.py (example_1)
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

def example_1():
    """
    示例 1：基础路由器（按问题类型路由）

    目标：实现按问题类型路由到不同代理
    知识点：
      - 路由器代理的设计模式
      - 意图识别与分类
      - 目标代理选择逻辑
    """
    print("\n===== 示例 1：基础路由器（按问题类型路由） =====")

    # 技术问题工具
    @tool
    def solve_code_issue(language: str, error_desc: str) -> str:
        """解决编程问题。"""
        solutions = {
            "python": "检查缩进、导入语句和变量名拼写",
            "java": "检查类名、包声明和依赖配置",
            "javascript": "检查语法错误、异步处理和 DOM 操作",
        }
        return f"针对 {language} 的建议: {solutions.get(language.lower(), '请提供详细错误信息')}"

    # 文档问题工具
    @tool
    def search_documentation(keyword: str) -> str:
        """搜索技术文档。"""
        docs = {
            "安装": "请参考安装文档：pip install package-name",
            "配置": "配置文件位于 /etc/config.yaml",
            "API": "API 文档地址：https://api.example.com/docs",
            "部署": "部署文档：支持 Docker、K8s、传统部署",
        }
        for kw, doc in docs.items():
            if kw in keyword:
                return doc
        return "未找到相关文档，请联系技术支持"

    # 计费问题工具
    @tool
    def query_billing(account_id: str) -> str:
        """查询账单信息。"""
        bills = {
            "ACC001": {"amount": 299.00, "status": "已支付", "date": "2024-04-01"},
            "ACC002": {"amount": 599.00, "status": "待支付", "date": "2024-04-05"},
        }
        return str(bills.get(account_id, {"status": "账户不存在"}))

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 路由器代理
    router_agent = create_agent(
        model=model,
        tools=[],
        system_prompt="""你是一个路由器，请分析用户问题并决定路由到哪个代理：
- 如果是编程/代码问题，回复："ROUTE:tech_support"
- 如果是文档/使用说明问题，回复："ROUTE:docs"
- 如果是账单/付费问题，回复："ROUTE:billing"
- 如果无法判断，回复："ROUTE:general"

只需回复 ROUTE 指令，不需要额外解释。""",
    )

    # 技术支持代理
    tech_agent = create_agent(
        model=model, tools=[solve_code_issue], system_prompt="你是技术支持工程师，负责解决编程问题。"
    )

    # 文档代理
    docs_agent = create_agent(
        model=model, tools=[search_documentation], system_prompt="你是文档助手，负责回答产品使用问题。"
    )

    # 计费代理
    billing_agent = create_agent(
        model=model, tools=[query_billing], system_prompt="你是计费助手，负责处理账单和付费相关问题。"
    )

    # 路由映射
    route_map = {
        "tech_support": tech_agent,
        "docs": docs_agent,
        "billing": billing_agent,
    }

    def execute_route(question: str, route_response: str):
        """根据 route_map 动态匹配并执行对应的 agent"""
        # 从路由响应中提取 route key
        route_key = None
        for key in route_map.keys():
            if key in route_response:
                route_key = key
                break

        if route_key:
            print(f"[执行路由] -> {route_key}")
            result = route_map[route_key].invoke(
                {"messages": [("user", question)]}, config={"callbacks": [langfuse_handler]}
            )
            return result["messages"][-1].content
        else:
            print("[执行路由] -> 未匹配到路由，使用通用处理")
            return "抱歉，无法识别您的问题类型"

    # 测试场景 1：技术问题
    print("\n--- 场景 1：路由到技术支持 ---")
    question1 = "我的 Python 代码报错了，提示缩进错误"
    print(f"用户：{question1}")
    route_result = router_agent.invoke({"messages": [("user", question1)]}, config={"callbacks": [langfuse_handler]})
    route = route_result["messages"][-1].content
    print(f"路由决定：{route}")
    response = execute_route("我的 Python 代码提示缩进错误，请帮我解决", route)
    print(f"技术回复：{response}")

    # 测试场景 2：文档问题
    print("\n--- 场景 2：路由到文档查询 ---")
    question2 = "这个软件怎么安装？"
    print(f"用户：{question2}")
    route_result = router_agent.invoke({"messages": [("user", question2)]}, config={"callbacks": [langfuse_handler]})
    route = route_result["messages"][-1].content
    print(f"路由决定：{route}")
    response = execute_route("请告诉我如何安装这个软件", route)
    print(f"文档回复：{response}")

    # 测试场景 3：计费问题
    print("\n--- 场景 3：路由到计费查询 ---")
    question3 = "我想知道账户 ACC002 的账单状态"
    print(f"用户：{question3}")
    route_result = router_agent.invoke({"messages": [("user", question3)]}, config={"callbacks": [langfuse_handler]})
    route = route_result["messages"][-1].content
    print(f"路由决定：{route}")
    response = execute_route("查询账户 ACC002 的账单", route)
    print(f"计费回复：{response}")

if __name__ == "__main__":
    example_1()
