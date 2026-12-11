"""
Lesson 01 - 示例 3：多工具协作 Agent
源文件: lesson01_environment_and_quickstart.py (example_3)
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

def example_3():
    """
    示例 3：多工具协作 Agent

    目标：掌握多工具 Agent 的创建和使用
    知识点：
      - 定义多个工具
      - Agent 自动选择合适工具
      - 工具组合使用
    """
    print("\n===== 示例 3：多工具协作 Agent =====")

    @tool
    def calculator(expression: str) -> str:
        """计算数学表达式的结果。"""
        try:
            return f"计算结果: {eval(expression)}"
        except Exception as e:
            return f"计算错误: {e}"

    @tool
    def get_current_time() -> str:
        """获取当前时间。"""
        from datetime import datetime

        return f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    @tool
    def convert_temperature(value: float, unit: str) -> str:
        """在摄氏度和华氏度之间转换温度。"""
        if unit.upper() == "C":
            return f"{value}°C = {value * 9 / 5 + 32:.1f}°F"
        elif unit.upper() == "F":
            return f"{value}°F = {(value - 32) * 5 / 9:.1f}°C"
        return "错误：单位必须是 'C' 或 'F'"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai")

    agent = create_agent(
        model=model,
        tools=[calculator, get_current_time, convert_temperature],
        system_prompt="""你是一个实用助手，可以帮助用户：
- 进行数学计算
- 查询当前时间
- 转换温度单位

请根据用户的问题，选择合适的工具来帮忙。""",
    )

    print("\n--- 测试 1：数学计算 ---")
    result1 = agent.invoke(
        {"messages": [("user", "计算 25 加 37 乘以 2 等于多少？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI 回复: {result1['messages'][-1].content}")

    print("\n--- 测试 2：时间查询 ---")
    result2 = agent.invoke(
        {"messages": [("user", "现在几点了？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI 回复: {result2['messages'][-1].content}")

    print("\n--- 测试 3：温度转换 ---")
    result3 = agent.invoke(
        {"messages": [("user", "100 华氏度是多少摄氏度？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI 回复: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
