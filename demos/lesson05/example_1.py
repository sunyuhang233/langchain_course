"""
Lesson 05 - 示例 1：Agent 架构深度解析
源文件: lesson05_agent_basics.py (example_1)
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

def example_1():
    """
    示例 1：Agent 架构深度解析

    目标：理解 Agent 的内部工作原理
    知识点：
      - Agent 的执行流程
      - ReAct 模式详解
      - 消息流转过程
    """
    print("\n===== 示例 1：Agent 架构深度解析 =====")

    # 定义工具
    @tool
    def search(query: str) -> str:
        """搜索信息。"""
        return f"搜索结果: 关于 '{query}' 的相关信息..."

    @tool
    def calculator(expression: str) -> str:
        """计算表达式。"""
        try:
            return str(eval(expression))
        except Exception:
            return "计算错误"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    # 创建 Agent
    agent = create_agent(
        model=model, tools=[search, calculator], system_prompt="你是一个助手，可以搜索信息和进行计算。"
    )

    # 使用 stream 查看每一步的执行
    print("\n--- Agent 执行流程（逐步显示）---")
    for step in agent.stream(
        {"messages": [("user", "搜索 Python 的最新版本，然后计算 2+3")]},
        stream_mode="updates",
        version="v2",
        config={"callbacks": [langfuse_handler]},
    ):
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：agent.stream() 与 stream_mode="updates"
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # agent.stream() 以流式方式逐步返回 Agent 的执行过程。
        #
        # stream_mode="updates" 表示每次只返回最新变化的数据，
        # 而不是返回完整状态。这样可以看到 Agent 每一步做了什么。
        #
        # step 的结构：
        #   step = {
        #       "data": {                          # 各节点的数据
        #           "model": {                     # 节点名（model, tools, agent 等）
        #               "messages": [AIMessage(...)]  # 该节点输出的消息
        #           },
        #           "tools": {
        #               "messages": [ToolMessage(...)]
        #           }
        #       }
        #   }
        #
        # 遍历 step["data"].items() 可以获取每个节点的输出，
        # data["messages"][-1] 取最新消息（最近一条）。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        for node, data in step["data"].items():
            if data.get("messages"):
                msg = data["messages"][-1]
                print(f"\n[节点: {node}]")
                print(f"类型: {msg.type}")
                print(f"内容: {msg.content[:150]}...")

    print("\n--- 最终结果 ---")
    result = agent.invoke({"messages": [("user", "计算 10 乘以 5")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
