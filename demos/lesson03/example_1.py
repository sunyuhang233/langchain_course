"""
Lesson 03 - 示例 1：工具定义的最佳实践
源文件: lesson03_tools_advanced.py (example_1)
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

def example_1():
    """
    示例 1：工具定义的最佳实践

    目标：掌握工具定义的多种方式和最佳实践
    知识点：
      - 基础工具定义（@tool 装饰器）
      - 自定义工具名称
      - 自定义工具描述
      - 类型提示的重要性
    """
    print("\n===== 示例 1：工具定义的最佳实践 =====")

    # 方式 1：基础工具定义（推荐）
    # docstring 会被 AI 读取，用于理解工具功能
    @tool
    def search_news(keyword: str, limit: int = 5) -> str:
        """
        搜索最新新闻信息。

        这个函数用于检索与关键词相关的新闻。

        参数:
            keyword: 搜索关键词，例如 "AI"、"科技"
            limit: 返回结果数量，默认 5 条

        返回:
            新闻摘要列表
        """
        news_db = {
            "AI": ["AI 技术突破：GPT-5 发布", "AI 在医疗领域的应用", "AI 助手成为日常标配"],
            "科技": ["量子计算新进展", "5G 网络覆盖全球", "区块链技术成熟应用"],
        }
        results = news_db.get(keyword, ["暂无相关新闻"])
        return "\n".join(results[:limit])

    # 方式 2：自定义工具名称
    # 当函数名不够清晰时，可以自定义工具名
    @tool("weather_query")  # 自定义名称
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：@tool("custom_name") 自定义工具名称
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @tool 装饰器接受一个字符串参数作为工具的自定义名称。
    # 默认情况下，工具名称就是函数名。当函数名不够语义化
    # 或需要与外部系统对齐时，可以显式指定名称。
    #
    # 示例：
    #   @tool("weather_query")
    #   def get_weather_info(city: str) -> str: ...
    #
    # 对 AI 可见的名称是 "weather_query"，而不是 "get_weather_info"。
    # 这在工具注册到 Agent 时非常重要。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def get_weather_info(city: str) -> str:
        """
        查询城市天气。

        参数:
            city: 城市名称

        返回:
            天气描述
        """
        weather_db = {"北京": "晴朗，25°C", "上海": "多云，22°C", "广州": "阵雨，28°C"}
        return weather_db.get(city, f"无法查询 {city} 的天气")

    # 方式 3：自定义描述
    # 当 docstring 不够清晰时，可以覆盖描述
    @tool("calc", description="执行数学运算。适用于所有数学计算问题。")
    def calculate(expression: str) -> str:
        """计算数学表达式。"""
        try:
            return str(eval(expression))
        except Exception as e:
            return f"计算错误: {e}"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建 Agent
    agent = create_agent(
        model=model,
        tools=[search_news, get_weather_info, calculate],
        system_prompt="你是一个多功能助手，可以查询新闻、天气和进行数学计算。",
    )

    # 测试 1：新闻查询
    print("\n--- 测试 1：新闻查询 ---")
    result1 = agent.invoke(
        {"messages": [("user", "最近有什么 AI 相关的新闻？")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"AI: {result1['messages'][-1].content}")

    # 测试 2：天气查询
    print("\n--- 测试 2：天气查询 ---")
    result2 = agent.invoke({"messages": [("user", "北京天气怎么样？")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result2['messages'][-1].content}")

    # 测试 3：数学计算
    print("\n--- 测试 3：数学计算 ---")
    result3 = agent.invoke({"messages": [("user", "计算 (15 + 25) 乘以 3")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
