"""
Lesson 01 - 示例 2：带工具的 Agent - 天气查询
源文件: lesson01_environment_and_quickstart.py (example_2)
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

def example_2():
    """
    示例 2：带工具的 Agent - 天气查询

    目标：创建能调用工具的 Agent
    知识点：
      - 使用 @tool 装饰器定义工具
      - 工具列表传递给 Agent
      - Agent 自动选择合适的工具
    """
    print("\n===== 示例 2：带工具的 Agent =====")

    @tool
    def get_weather(city: str) -> str:
        """
        查询指定城市的天气情况。

        参数:
            city: 城市名称，例如 "北京"、"上海"

        返回:
            天气情况的描述字符串
        """
        weather_db = {
            "北京": "晴朗，25°C，适宜出行",
            "上海": "多云，22°C，建议带伞",
            "广州": "阵雨，28°C，注意防雨",
            "深圳": "晴天，30°C，注意防晒",
        }
        return weather_db.get(city, f"抱歉，暂无法查询 {city} 的天气")
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # @tool 装饰器：将函数转为 LangChain Tool
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #
        # 工作原理：
        #   1. 函数名 → 工具名称
        #      "get_weather" → AI 看到的工具名
        #   2. 函数 docstring → 工具描述
        #      AI 通过它理解工具用途
        #   3. 参数类型注解 → JSON Schema
        #      city: str → {"city": {"type": "string"}}
        #   4. 函数体 → 实际执行的代码
        #
        # 最佳实践：
        #   - 函数名要有意义
        #   - docstring 要清晰描述功能和参数
        #   - 参数类型注解要准确
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai")

    agent = create_agent(
        model=model,
        tools=[get_weather],
        system_prompt="你是一个天气助手，帮助用户查询天气信息。",
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # tools=[get_weather]：传入工具列表
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Agent 会自动：
    #   1. 将工具注册给模型（model.bind_tools）
    #   2. 在对话中决定何时调用哪个工具
    #   3. 执行工具并将结果反馈给模型
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    result = agent.invoke(
        {"messages": [("user", "北京的天气怎么样？")]},
        config={"callbacks": [langfuse_handler]},
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Agent 发现用户问天气时，会自动：
    #   1. 调用 get_weather(city="北京")
    #   2. 拿到工具返回结果
    #   3. 生成最终回答
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print(f"AI 回复: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
