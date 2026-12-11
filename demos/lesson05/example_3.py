"""
Lesson 05 - 示例 3：ReAct 模式深度理解
源文件: lesson05_agent_basics.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from typing import Any
from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from langchain.agents.middleware import AgentState, Runtime
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：ReAct 模式深度理解

    目标：深入理解 Reasoning + Acting 模式
    知识点：
      - Reasoning：推理步骤
      - Acting：行动（工具调用）
      - Observation：观察结果
      - 循环直到完成
    """
    print("\n===== 示例 3：ReAct 模式深度理解 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ReAct 模式（Reasoning + Acting）图示
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # 用户提问："广州现在的天气舒适吗？"
    #
    #   ┌──────────────────────────────────────────────────────┐
    #   │                    用户输入问题                         │
    #   └──────────────────────┬───────────────────────────────┘
    #                          │
    #                          ▼
    #   ┌──────────────────────────────────────────────────────┐
    #   │  ① Reasoning（推理）                                    │
    #   │  AI 思考：要判断天气是否舒适，                            │
    #   │  我需要知道温度和湿度。                                   │
    #   │  → 决定调用 get_temperature("广州")                      │
    #   └──────────────────────┬───────────────────────────────┘
    #                          │
    #                          ▼
    #   ┌──────────────────────────────────────────────────────┐
    #   │  ② Acting（行动）                                       │
    #   │  执行工具调用：get_temperature("广州")                   │
    #   │  → 返回："28"                                          │
    #   └──────────────────────┬───────────────────────────────┘
    #                          │
    #                          ▼
    #   ┌──────────────────────────────────────────────────────┐
    #   │  ③ Observation（观察）                                  │
    #   │  AI 收到工具结果：温度 = 28°C                            │
    #   │  AI 思考：还需要湿度才能综合判断                          │
    #   │  → 决定调用 get_humidity("广州")                        │
    #   └──────────────────────┬───────────────────────────────┘
    #                          │
    #                          ▼
    #   ┌──────────────────────────────────────────────────────┐
    #   │  ② Acting（行动）                                       │
    #   │  执行工具调用：get_humidity("广州")                      │
    #   │  → 返回："80"                                          │
    #   └──────────────────────┬───────────────────────────────┘
    #                          │
    #                          ▼
    #   ┌──────────────────────────────────────────────────────┐
    #   │  ③ Observation（观察）                                  │
    #   │  AI 收到工具结果：湿度 = 80%                             │
    #   │  AI 思考：温度 28°C + 湿度 80% → 闷热                    │
    #   └──────────────────────┬───────────────────────────────┘
    #                          │
    #                          ▼
    #   ┌──────────────────────────────────────────────────────┐
    #   │  ④ 最终回答（Answer）                                    │
    #   │  "广州目前温度 28°C，湿度 80%，属于闷热天气，                │
    #   │   建议减少户外活动，注意防暑降温。"                         │
    #   └──────────────────────────────────────────────────────┘
    #
    # 简单循环表示：
    #
    #   Reasoning → Acting → Observation ──┐
    #       ▲                               │
    #       │         需要更多数据？           │
    #       └──────────── 是 ───────────────┘
    #       │
    #       否
    #       │
    #       ▼
    #    最终回答（Answer）
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 创建需要多步推理的场景
    @tool
    def get_temperature(city: str) -> str:
        """获取城市温度。"""
        temps = {"北京": 25, "上海": 22, "广州": 28}
        return str(temps.get(city, 20))

    @tool
    def get_humidity(city: str) -> str:
        """获取城市湿度。"""
        humidity = {"北京": 40, "上海": 65, "广州": 80}
        return str(humidity.get(city, 50))

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[get_temperature, get_humidity],
        system_prompt="""你是一个天气分析师。
使用工具获取数据后，综合分析天气情况。
如果温度>25 且湿度>70，说明闷热；
如果温度<15，说明寒冷；
否则说明舒适。""",
    )

    print("\n--- ReAct 多步推理 ---")
    print("用户: 广州现在的天气舒适吗？")
    print("\n执行流程:")

    for step in agent.stream(
        {"messages": [("user", "广州现在的天气舒适吗？需要综合温度和湿度分析")]},
        stream_mode="updates",
        version="v2",
        config={"callbacks": [langfuse_handler]},
    ):
        for node, data in step["data"].items():
            if data.get("messages"):
                msg = data["messages"][-1]
                print(f"\n步骤 [{node}]:")
                if msg.type == "ai":
                    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    # 代码解释：msg.tool_calls
                    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    # tool_calls 是 AIMessage 上的属性，是工具调用列表。
                    # 每个元素是一个字典：
                    #   {
                    #       "name": "get_weather",    # 工具名
                    #       "args": {"city": "北京"}, # 工具参数
                    #       "id": "call_abc123",      # 调用ID
                    #       "type": "tool_call",      # 类型标识
                    #   }
                    #
                    # 判断模型想调用工具还是直接回答：
                    #   if msg.tool_calls:  -> 想调用工具
                    #   else:              -> 想直接回答
                    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    if hasattr(msg, "tool_calls") and msg.tool_calls:
                        print(f"  → 调用工具: {msg.tool_calls[0]['name']}")
                    else:
                        print(f"  → 最终答案: {msg.content[:100]}...")
                elif msg.type == "tool":
                    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    # 代码解释：msg.type == "ai" 和 msg.type == "tool"
                    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    # msg.type 是消息类型标识，常见值：
                    #
                    #   "ai"   -> AIMessage，模型生成的消息
                    #           可能包含 tool_calls（想调用工具）
                    #           或 content（直接回答）
                    #
                    #   "tool" -> ToolMessage，工具执行结果
                    #           content 字段包含工具返回值
                    #
                    #   "human" -> HumanMessage，用户输入
                    #   "system" -> SystemMessage，系统提示
                    #
                    # 在 stream 中通过 msg.type 可以区分当前是
                    # 模型输出阶段还是工具返回阶段。
                    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                    print(f"  ← 工具返回: {msg.content}")

if __name__ == "__main__":
    example_3()
