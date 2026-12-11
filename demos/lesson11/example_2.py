"""
Lesson 11 - 示例 2：条件边 - 分支逻辑
源文件: lesson11_langgraph_basics.py (example_2)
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

def example_2():
    """
    示例 2：条件边 - 分支逻辑

    目标：掌握条件路由
    知识点：
      - 条件边（Conditional Edges）
      - 动态路由
      - 分支逻辑
    """
    print("\n===== 示例 2：条件边 - 分支逻辑 =====")

    class RouteState(TypedDict):
        question: str
        answer: str

    # 路由函数
    def route_question(state: RouteState) -> str:
        """根据问题类型路由。"""
        question = state["question"].lower()
        if "天气" in question:
            print("[路由] → 天气节点")
            return "weather_node"
        elif "时间" in question:
            print("[路由] → 时间节点")
            return "time_node"
        else:
            print("[路由] → 默认节点")
            return "default_node"

    # 节点
    def weather_node(state: RouteState) -> dict:
        return {"answer": "今天天气晴朗，25°C"}

    def time_node(state: RouteState) -> dict:
        from datetime import datetime

        return {"answer": f"当前时间: {datetime.now().strftime('%H:%M:%S')}"}

    def default_node(state: RouteState) -> dict:
        return {"answer": "抱歉，我只能回答天气和时间相关的问题"}

    # 构建图
    builder = StateGraph(RouteState)

    builder.add_node("weather_node", weather_node)
    builder.add_node("time_node", time_node)
    builder.add_node("default_node", default_node)

    # 条件边
    builder.add_conditional_edges(
        START,
        route_question,
        {"weather_node": "weather_node", "time_node": "time_node", "default_node": "default_node"},
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：add_conditional_edges 路由字典
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # add_conditional_edges 的第三个参数是一个路由字典：
    #
    #   builder.add_conditional_edges(
    #       "source_node",          # 从哪个节点出发
    #       route_function,         # 路由函数（返回字符串）
    #       {"key": "target_node"}  # 路由字典：将返回值映射到实际节点名
    #   )
    #
    # 工作流程：
    #   1. route_function 返回一个字符串（如 "weather_node"）
    #   2. 字典将返回值映射到实际节点名
    #   3. 如果返回的值不在字典的键中，会报错
    #
    # 字典的值也可以是 START 或 END：
    #   {"yes": "process_node", "no": END}
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    builder.add_edge("weather_node", END)
    builder.add_edge("time_node", END)
    builder.add_edge("default_node", END)

    graph = builder.compile()

    # 测试不同问题
    print("\n--- 测试 1：天气问题 ---")
    result1 = graph.invoke({"question": "今天天气怎么样？", "answer": ""}, config={"callbacks": [langfuse_handler]})
    print(f"回答: {result1['answer']}")

    print("\n--- 测试 2：时间问题 ---")
    result2 = graph.invoke({"question": "现在几点了？", "answer": ""}, config={"callbacks": [langfuse_handler]})
    print(f"回答: {result2['answer']}")

    print("\n--- 测试 3：其他问题 ---")
    result3 = graph.invoke({"question": "什么是量子力学？", "answer": ""}, config={"callbacks": [langfuse_handler]})
    print(f"回答: {result3['answer']}")

if __name__ == "__main__":
    example_2()
