"""
Lesson 02 - 示例 2：消息类型与多轮对话
源文件: lesson02_models_and_messages.py (example_2)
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

def example_2():
    """
    示例 2：消息类型与多轮对话

    目标：深入理解不同类型的消息及其用法
    知识点：
      - SystemMessage：系统指令
      - HumanMessage：用户消息
      - AIMessage：AI 回复（可手动构建）
      - 多轮对话历史管理
    """
    print("\n===== 示例 2：消息类型与多轮对话 =====")

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai")

    # 创建翻译 Agent
    agent = create_agent(model=model, system_prompt="你是一个专业的翻译助手，擅长中英互译。")

    # 第一轮对话
    print("\n--- 第一轮对话 ---")
    result1 = agent.invoke(
        {"messages": [HumanMessage("请翻译：Hello, World!")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"用户: Hello, World!")
    print(f"AI: {result1['messages'][-1].content}")

    # 第二轮对话（手动添加 AI 回复到历史）
    print("\n--- 第二轮对话（使用 AIMessage 构建历史）---")
    result2 = agent.invoke(
        {
            "messages": [
                SystemMessage("你是一个专业的中英翻译助手。"),
                HumanMessage("请翻译：Hello, World!"),
                AIMessage(result1["messages"][-1].content),  # 上一轮的回复
                HumanMessage("再翻译一下：Good morning!"),
            ]
        },
        config={"callbacks": [langfuse_handler]},
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：消息类型
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # SystemMessage: 系统指令，设定 AI 的角色和行为。
    # HumanMessage: 用户发送的消息。
    # AIMessage: AI 的回复，可以手动构建用于维护
    # 对话历史。result1["messages"][-1].content 获取
    # 上一轮 AI 回复的文本内容。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print(f"用户: Good morning!")
    print(f"AI: {result2['messages'][-1].content}")

    # 查看完整对话历史
    print("\n--- 完整对话历史 ---")
    for i, msg in enumerate(result2["messages"]):
        print(f"消息 {i+1}: [{msg.type}] {msg.content[:80]}...")

if __name__ == "__main__":
    example_2()
