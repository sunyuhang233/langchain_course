"""
Lesson 09 - 示例 5：综合实战 - 预约管理系统
源文件: lesson09_short_term_memory.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_5():
    """
    示例 5：综合实战 - 预约管理系统

    目标：创建带记忆的预约管理 Agent
    知识点：
      - 多轮对话收集信息
      - 状态维护
      - 完整的短期记忆应用
    """
    print("\n===== 示例 5：综合实战 - 预约管理系统 =====")

    checkpointer = InMemorySaver()

    # 预约存储
    appointments = {}

    @tool
    def create_appointment(date: str, time: str, purpose: str) -> str:
        """
        创建预约。

        参数:
            date: 日期（如 "2024-01-15"）
            time: 时间（如 "14:00"）
            purpose: 预约目的

        返回:
            预约结果
        """
        appointment_id = len(appointments) + 1
        appointments[appointment_id] = {"date": date, "time": time, "purpose": purpose}
        return f"✅ 预约已创建\nID: {appointment_id}\n时间: {date} {time}\n目的: {purpose}"

    @tool
    def list_appointments() -> str:
        """列出所有预约。"""
        if not appointments:
            return "暂无预约记录"

        output = "预约列表:\n"
        for aid, apt in appointments.items():
            output += f"{aid}. {apt['date']} {apt['time']} - {apt['purpose']}\n"

        return output

    @tool
    def cancel_appointment(appointment_id: int) -> str:
        """
        取消预约。

        参数:
            appointment_id: 预约 ID
        """
        if appointment_id in appointments:
            del appointments[appointment_id]
            return f"预约 {appointment_id} 已取消"
        return f"未找到预约 {appointment_id}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[create_appointment, list_appointments, cancel_appointment],
        system_prompt="""你是一个预约管理助手，可以：
- 创建新的预约
- 查看所有预约
- 取消预约

记住用户的预约信息，帮助管理日程。""",
        checkpointer=checkpointer,
    )

    print("\n--- 测试 1：创建预约 ---")
    result1 = agent.invoke(
        {"messages": [("user", "帮我预约明天下午 3 点看医生")]},
        config={"configurable": {"thread_id": "appointment_001"}, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：查看预约 ---")
    result2 = agent.invoke(
        {"messages": [("user", "我有哪些预约？")]},
        config={"configurable": {"thread_id": "appointment_001"}, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
