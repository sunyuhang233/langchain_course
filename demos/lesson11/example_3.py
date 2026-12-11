"""
Lesson 11 - 示例 3：消息图 - 对话流程
源文件: lesson11_langgraph_basics.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from typing import TypedDict, Annotated, List
import operator
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：消息图 - 对话流程

    目标：使用 MessagesState 构建对话图
    知识点：
      - MessagesState
      - 多轮对话
      - 消息历史
    """
    print("\n===== 示例 3：消息图 - 对话流程 =====")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    # 定义节点
    def call_model(state: MessagesState) -> dict:
        """调用 LLM。"""
        print(f"[节点] 调用 LLM...{state}")
        response = model.invoke(state["messages"])
        return {"messages": [response]}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：MessagesState 内置结构
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # MessagesState 是 LangGraph 提供的内置状态类：
    #
    #   class MessagesState(TypedDict):
    #       messages: Annotated[List[BaseMessage], add_messages]
    #
    #   - messages: 消息列表，使用 add_messages 作为 Reducer
    #   - add_messages: LangGraph 专用的消息合并函数
    #     → 自动去重（通过消息 ID）
    #     → 追加新消息
    #     → 处理 ToolMessage 与 AIMessage 的关联
    #
    # 相比 operator.add，add_messages 更智能：
    #   - 它理解消息的语义结构
    #   - 能正确处理工具调用/响应的配对
    #   - 支持消息更新（同 ID 覆盖）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 构建图
    builder = StateGraph(MessagesState)
    builder.add_node("llm", call_model)

    builder.add_edge(START, "llm")
    builder.add_edge("llm", END)

    graph = builder.compile()

    # 运行
    print("\n--- 测试 ---")
    result = graph.invoke(
        {"messages": [HumanMessage("你好，请简单介绍一下 LangGraph")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
