"""
Lesson 01 - 示例 5：完整实战项目 - 智能助手
源文件: lesson01_environment_and_quickstart.py (example_5)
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

def example_5():
    """
    示例 5：完整实战项目 - 智能助手

    目标：综合运用所有知识，创建生产级 Agent
    知识点：
      - 完整的工具定义流程
      - 模型参数配置
      - 系统提示词设计
      - 回调追踪
    """
    print("\n===== 示例 5：完整实战项目 - 智能助手 =====")

    @tool
    def search_knowledge_base(query: str, max_results: int = 3) -> str:
        """
        在知识库中搜索相关信息。

        参数:
            query: 搜索关键词
            max_results: 返回结果的最大数量，默认 3 条
        """
        knowledge_base = {
            "langchain": "LangChain 是用于构建 LLM 应用的开源框架。",
            "agent": "Agent 是结合 LLM 和工具的智能代理。",
            "tool": "Tool 是 Agent 可以调用的函数。",
            "rag": "RAG 是检索增强生成技术。",
        }
        results = []
        for key, value in knowledge_base.items():
            if key in query.lower() or query in key:
                results.append(value)
        if results:
            return "\n".join(results[:max_results])
        return f"未找到关于 '{query}' 的相关信息"

    @tool
    def get_weather(city: str) -> str:
        """查询指定城市的当前天气。"""
        weather_db = {
            "北京": "晴朗，25°C，湿度 40%",
            "上海": "多云，22°C，湿度 65%",
            "广州": "阵雨，28°C，湿度 80%",
            "深圳": "晴天，30°C，湿度 70%",
        }
        return weather_db.get(city, f"暂无法查询 {city} 的天气")

    @tool
    def get_current_time() -> str:
        """获取当前日期和时间。"""
        from datetime import datetime

        return f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    model = init_chat_model(
        "doubao-seed-2.0-lite",
        model_provider="openai",
        temperature=0.5,
        timeout=30,
        max_tokens=500,
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # init_chat_model 带完整参数配置
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # temperature=0.5  → 中等创造性
    # timeout=30       → API 超时 30 秒
    # max_tokens=500   → 最多生成 500 个 token
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    agent = create_agent(
        model=model,
        tools=[search_knowledge_base, get_weather, get_current_time],
        system_prompt="""你是一个多功能智能助手，可以：
- 回答关于 AI 和编程的问题
- 查询天气信息
- 提供当前时间

请根据用户需求，选择合适的工具提供帮助。""",
    )

    print("\n--- 测试 1：知识问答 ---")
    result1 = agent.invoke(
        {"messages": [("user", "什么是 LangChain？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"用户: 什么是 LangChain？")
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：天气查询 ---")
    result2 = agent.invoke(
        {"messages": [("user", "上海今天天气如何？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"用户: 上海今天天气如何？")
    print(f"AI: {result2['messages'][-1].content}")

    print("\n--- 测试 3：时间查询 ---")
    result3 = agent.invoke(
        {"messages": [("user", "现在几点了？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"用户: 现在几点了？")
    print(f"AI: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
