"""
Lesson 03 - 示例 2：高级参数 Schema（Pydantic）
源文件: lesson03_tools_advanced.py (example_2)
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

def example_2():
    """
    示例 2：高级参数 Schema（Pydantic）

    目标：使用 Pydantic 定义复杂的工具参数
    知识点：
      - Pydantic BaseModel 定义参数
      - Field 添加参数描述和默认值
      - Literal 类型限制输入选项
    """
    print("\n===== 示例 2：高级参数 Schema（Pydantic）=====")

    # 定义输入 Schema
    class TravelQuery(BaseModel):
        """旅行查询的输入参数。"""

        origin: str = Field(description="出发城市")
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：Pydantic Field(description=...)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # Field(description=...) 为 Pydantic 模型的每个字段添加描述信息。
        # 这些描述会被 LangChain 提取并传递给 AI，帮助 AI 理解
        # 每个参数的含义，从而更准确地调用工具。
        #
        # 示例：
        #   origin: str = Field(description="出发城市")
        #
        # AI 看到的是：
        #   origin (string): 出发城市
        #
        # 没有 description 的字段，AI 只能看到字段名和类型，
        # 理解能力会大幅下降。始终为工具参数添加 description。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        destination: str = Field(description="目的地城市")
        date: str = Field(description="出行日期，格式：YYYY-MM-DD")
        travel_class: Literal["经济舱", "商务舱", "头等舱"] = Field(default="经济舱", description="舱位等级")

    # 使用 args_schema 定义复杂参数
    @tool(args_schema=TravelQuery)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：args_schema=TravelQuery 与 Pydantic
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # args_schema 参数允许使用 Pydantic BaseModel 类来定义
    # 工具的输入参数结构。这样做的好处：
    #
    # 1. 强类型验证：LangChain 会在调用前自动校验参数
    # 2. 完整的描述信息：Field(description=...) 会被传递给 AI
    # 3. IDE 智能提示：开发时获得自动补全
    # 4. 默认值支持：Field(default=...) 设置参数默认值
    #
    # 使用方式：
    #   class TravelQuery(BaseModel):
    #       origin: str = Field(description="出发城市")
    #       ...
    #
    #   @tool(args_schema=TravelQuery)
    #   def search_flights(origin: str, ...) -> str: ...
    #
    # 函数签名中的参数名必须与 BaseModel 中的字段名一致。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def search_flights(origin: str, destination: str, date: str, travel_class: str = "经济舱") -> str:
        """
        查询航班信息。

        这个工具用于搜索两个城市之间的航班。
        """
        # 模拟航班数据
        flights_db = {
            ("北京", "上海"): [
                {"time": "08:00", "price": 1200, "airline": "国航"},
                {"time": "14:00", "price": 980, "airline": "东航"},
                {"time": "19:00", "price": 1100, "airline": "南航"},
            ],
            ("上海", "广州"): [
                {"time": "09:00", "price": 1500, "airline": "东航"},
                {"time": "15:00", "price": 1300, "airline": "南航"},
            ],
        }

        route = (origin, destination)
        flights = flights_db.get(route, [])

        if not flights:
            return f"暂无 {origin} 到 {destination} 的航班"

        # 根据舱位调整价格
        price_multiplier = {"经济舱": 1.0, "商务舱": 2.5, "头等舱": 4.0}
        multiplier = price_multiplier.get(travel_class, 1.0)

        results = []
        for f in flights:
            price = int(f["price"] * multiplier)
            results.append(f"{f['airline']} {f['time']} - ¥{price} ({travel_class})")

        return f"{origin} → {destination} ({date}):\n" + "\n".join(results)

    # 定义另一个复杂 Schema
    class HotelQuery(BaseModel):
        """酒店预订的输入参数。"""

        city: str = Field(description="城市名称")
        check_in: str = Field(description="入住日期，格式：YYYY-MM-DD")
        check_out: str = Field(description="退房日期，格式：YYYY-MM-DD")
        room_type: Literal["标准间", "大床房", "套房"] = Field(default="标准间", description="房间类型")

    @tool(args_schema=HotelQuery)
    def search_hotels(city: str, check_in: str, check_out: str, room_type: str = "标准间") -> str:
        """
        查询酒店信息。

        这个工具用于搜索指定城市的酒店。
        """
        hotels_db = {
            "北京": [
                {"name": "北京饭店", "price": 800, "rating": 4.8},
                {"name": "王府井酒店", "price": 600, "rating": 4.5},
                {"name": "国贸大酒店", "price": 1200, "rating": 4.9},
            ],
            "上海": [
                {"name": "和平饭店", "price": 1500, "rating": 4.9},
                {"name": "浦东香格里拉", "price": 1300, "rating": 4.8},
            ],
        }

        hotels = hotels_db.get(city, [])
        if not hotels:
            return f"暂无 {city} 的酒店信息"

        # 根据房型调整价格
        price_multiplier = {"标准间": 1.0, "大床房": 1.2, "套房": 2.5}
        multiplier = price_multiplier.get(room_type, 1.0)

        results = []
        for h in hotels:
            price = int(h["price"] * multiplier)
            results.append(f"{h['name']} - ¥{price}/晚 (评分: {h['rating']})")

        return f"{city} 酒店 ({room_type}):\n" + "\n".join(results)

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建旅行助手 Agent
    agent = create_agent(
        model=model,
        tools=[search_flights, search_hotels],
        system_prompt="""你是一个专业的旅行规划助手，可以帮助用户：
- 查询航班信息
- 搜索酒店

请根据用户的需求，提供详细的出行建议。""",
    )

    # # 测试 1：查询航班
    print("\n--- 测试 1：查询航班 ---")
    result1 = agent.invoke(
        {"messages": [("user", "帮我查一下北京到上海的航班，明天出发，商务舱")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    # 测试 2：查询酒店
    print("\n--- 测试 2：查询酒店 ---")
    result2 = agent.invoke(
        {"messages": [("user", "上海有什么好酒店推荐？大床房，明天开始住两晚")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
