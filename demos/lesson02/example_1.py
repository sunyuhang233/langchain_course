"""
Lesson 02 - 示例 1：模型参数配置详解
源文件: lesson02_models_and_messages.py (example_1)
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

def example_1():
    """
    示例 1：模型参数配置详解

    目标：掌握模型的各种配置参数
    知识点：
      - temperature：控制输出随机性
      - max_tokens：限制输出长度
      - timeout：超时设置
      - 不同参数对输出的影响
    """
    print("\n===== 示例 1：模型参数配置详解 =====")

    # 配置 1：低温（确定性输出，适合精确任务）
    print("\n--- 配置 1：temperature=0（确定性输出）---")
    # model_deterministic = init_chat_model(
    #     "doubao-seed-2.0-lite", model_provider="openai", temperature=0  # 完全确定，每次输出相同
    # )
    # # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # # 代码解释：temperature=0
    # # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # # 控制输出随机性。0=完全确定（每次输出相同），
    # # 适合精确任务（数学、翻译）。
    # # 1=最大创意，适合创意写作。
    # # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # agent1 = create_agent(model=model_deterministic, system_prompt="你是一个数学助手，只返回计算结果，不添加其他内容。")

    # result1 = agent1.invoke({"messages": [("user", "2 + 2 = ?")]}, config={"callbacks": [langfuse_handler]})
    # print(f"回复: {result1['messages'][-1].content}")

    # # 配置 2：高温（创造性输出，适合创意任务）
    # print("\n--- 配置 2：temperature=0.9（创造性输出）---")
    # model_creative = init_chat_model(
    #     "doubao-seed-2.0-lite", model_provider="openai", temperature=0.9  # 高度随机，更有创意
    # )

    # agent2 = create_agent(model=model_creative, system_prompt="你是一个诗人，用诗意的语言回答任何问题。")

    # result2 = agent2.invoke({"messages": [("user", "描述一下春天的景色")]}, config={"callbacks": [langfuse_handler]})
    # print(f"回复: {result2['messages'][-1].content[:200]}...")

    # 配置 3：限制输出长度
    print("\n--- 配置 3：max_tokens=50（限制输出长度）---")
    model_short = init_chat_model(
        "doubao-seed-2.0-lite", model_provider="openai", max_tokens=50, extra_body={"thinking": {"type": "disabled"}}
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：max_tokens=50
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 限制模型输出的最大 token 数量。token 是文本的
    # 基本单位（英文约 1 token = 0.75 词，中文约
    # 1 token = 1.5-2 字）。50 tokens 大约 75-100 个
    # 中文字符。适合控制输出长度，防止模型长篇大论。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    agent3 = create_agent(model=model_short, system_prompt="你是一个简洁的助手，用最简短的语言回答问题。")

    result3 = agent3.invoke(
        {"messages": [("user", "什么是人工智能？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(result3)
    print(f"回复: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
