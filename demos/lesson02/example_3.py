"""
Lesson 02 - 示例 3：结构化输出（Structured Output）
源文件: lesson02_models_and_messages.py (example_3)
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
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：结构化输出（Structured Output）

    目标：让 AI 按照指定格式返回数据
    知识点：
      - 使用 dataclass 定义输出格式
      - response_format 参数
      - 结构化数据的应用场景
    """
    print("\n===== 示例 3：结构化输出 =====")

    # 定义输出格式（使用 dataclass）
    @dataclass
    class WeatherResponse:
        """天气查询的结构化响应格式。"""

        city: str  # 城市名称
        temperature: float  # 温度（摄氏度）
        condition: str  # 天气状况（如：晴朗、多云、雨天）
        suggestion: str  # 出行建议

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：@dataclass
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @dataclass 是 Python 的装饰器，自动为类生成
    # __init__、__repr__ 等方法。这里定义了一个结构
    # 化的响应格式，LangChain 会将其转换为 JSON Schema
    # 并通过模型的工具调用机制（function calling）要求
    # 模型返回符合格式的 JSON 数据。
    # 也可以用 Pydantic BaseModel 或 TypedDict。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 定义天气工具
    @tool
    def get_weather(city: str) -> str:
        """
        查询指定城市的天气情况。

        参数:
            city: 城市名称

        返回:
            天气描述
        """
        weather_db = {
            "北京": {"temp": 25, "condition": "晴朗"},
            "上海": {"temp": 22, "condition": "多云"},
            "广州": {"temp": 28, "condition": "阵雨"},
            "深圳": {"temp": 30, "condition": "晴天"},
        }
        data = weather_db.get(city, {"temp": 20, "condition": "未知"})
        return f"{city} {data['condition']}，{data['temp']}°C"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.5)

    # 创建带结构化输出的 Agent
    agent = create_agent(
        model=model,
        tools=[get_weather],
        system_prompt="你是一个天气助手",
        response_format=WeatherResponse,  # 指定响应格式
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：response_format=WeatherResponse
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 告诉 Agent 必须按照 WeatherResponse dataclass
    # 定义的格式返回数据。LangChain 会将 dataclass 转换
    # 为 JSON Schema，通过模型的 function calling 机制
    # 要求模型返回 JSON 格式数据，并自动解析为 Python 对象。
    # 注意：模型需要支持 function calling。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 调用 Agent
    result = agent.invoke({"messages": [("user", "北京的天气怎么样？")]}, config={"callbacks": [langfuse_handler]})

    # 打印结果
    print(f"用户: 北京的天气怎么样？")
    print(f"AI 回复: {result['messages'][-1].content}")

    # 打印结构化响应
    if "structured_response" in result:
        structured = result["structured_response"]
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：result["structured_response"]
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 当设置了 response_format 后，invoke() 返回的
        # result 字典中会新增 structured_response 键，
        # 其值是解析后的 WeatherResponse 对象。
        # 可以直接访问字段：structured.city、
        # structured.temperature 等。
        # 建议用 if "structured_response" in result: 安全访问。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        print("\n===== 结构化响应 =====")
        print(f"城市: {structured.city}")
        print(f"温度: {structured.temperature}°C")
        print(f"天气: {structured.condition}")
        print(f"建议: {structured.suggestion}")

if __name__ == "__main__":
    example_3()
