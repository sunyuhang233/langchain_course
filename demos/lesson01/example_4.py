"""
Lesson 01 - 示例 4：消息类型与对话历史
源文件: lesson01_environment_and_quickstart.py (example_4)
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

def example_4():
    """
    示例 4：消息类型与对话历史

    目标：理解不同类型的消息及其用法
    知识点：
      - SystemMessage、HumanMessage、AIMessage
      - 构建对话历史
      - 多轮对话
    """
    print("\n===== 示例 4：消息类型与对话历史 =====")

    from langchain.messages import SystemMessage, HumanMessage, AIMessage

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 消息类型
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # SystemMessage   → 系统指令（定义 Agent 行为）
    # HumanMessage    → 用户消息
    # AIMessage       → AI 回复
    # ToolMessage     → 工具返回结果
    #
    # 除了直接写 ("user", "内容") 元组外，
    # 也可以用这些类显式构建消息，更加清晰。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai")

    agent = create_agent(
        model=model,
        system_prompt="你是一个专业的中英翻译助手。",
    )

    print("\n--- 第一轮对话 ---")
    result1 = agent.invoke(
        {
            "messages": [
                SystemMessage("你是一个专业的中英翻译助手。"),
                HumanMessage("请翻译：Hello, World!"),
            ]
        },
        config={"callbacks": [langfuse_handler]},
    )
    print(f"用户: Hello, World!")
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 第二轮对话 ---")
    result2 = agent.invoke(
        {
            "messages": [
                SystemMessage("你是一个专业的中英翻译助手。"),
                HumanMessage("请翻译：Hello, World!"),
                # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                # AIMessage：将上一轮的 AI 回复作为历史传入
                # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                # 这样 Agent 能看到之前的对话，
                # 做出连续的翻译。
                # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                AIMessage(result1["messages"][-1].content),
                HumanMessage("再翻译一下：Good morning!"),
            ]
        },
        config={"callbacks": [langfuse_handler]},
    )
    print(f"用户: Good morning!")
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
