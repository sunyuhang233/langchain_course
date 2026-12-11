"""
Lesson 11 - 示例 1：最简图 - Hello World
源文件: lesson11_langgraph_basics.py (example_1)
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

def example_1():
    """
    示例 1：最简图 - Hello World

    目标：理解 LangGraph 图的基本结构
    知识点：
      - StateGraph 创建
      - 添加节点
      - 添加边
      - 编译和运行
    """
    print("\n===== 示例 1：最简图 - Hello World =====")

    # 定义状态
    class SimpleState(TypedDict):
        messages: Annotated[List[str], operator.add]

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：Annotated[..., operator.add] - Reducer 模式
    #     Annotated[type, reducer] 是 Python 的类型提示扩展
    # 第一个参数：类型（如 List[str]）
    # 第二个参数：Reducer 函数（告诉 LangGraph 如何合并更新）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangGraph 图的核心是"状态"。每个节点可以读取和修改状态。
    # 但多个节点可能同时修改状态，如何合并这些修改？
    #
    # 答案：Reducer（归约函数）。
    #
    #   class SimpleState(TypedDict):
    #       messages: Annotated[List[str], operator.add]
    #                                  ↑
    #                          Reducer 函数
    #
    # Reducer 的作用：
    #   - 当节点返回 {"messages": ["hello"]} 时
    #   - LangGraph 不会用 ["hello"] 替换整个 messages 列表
    #   - 而是调用 operator.add(old_messages, ["hello"]) 来追加
    #   - 结果: ["hello"] 被追加到现有列表
    #
    # 常用 Reducer：
    #   - operator.add: 追加到列表（最常用）
    #   - lambda x, y: y: 完全替换（不用 Annotated 时的默认行为）

    # l = [lambda x: x ** 2, lambda x: x ** 3, lambda x: x ** 4]

    # for f in l:
    #     print(f(2))

    #     def f1(x):
    #     return x ** 2

    # def f2(x):
    #     return x ** 3

    # def f3(x):
    #     return x ** 4

    # l = [f1, f2, f3]

    # for f in l:
    #     print(f(2))

    # 如果没有 Annotated：
    #   class SimpleState(TypedDict):
    #       messages: List[str]
    #   → 节点返回 {"messages": ["hello"]} 会完全替换 messages
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 定义节点函数
    def node_greeting(state: SimpleState) -> dict:
        """问候节点。"""
        print("[节点] 执行问候节点")
        return {"messages": ["你好！欢迎使用 LangGraph!"]}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：节点的部分更新语义
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 节点函数返回一个 dict，这个 dict 是**部分更新**：
    #
    #   def my_node(state) -> dict:
    #       return {"field_a": "new_value"}
    #       # 只更新 field_a，其他字段保持不变
    #
    #   这等价于:
    #   new_state = {**state, "field_a": "new_value"}
    #
    # 重要：
    #   - 节点不需要返回完整状态
    #   - 只返回它修改的字段
    #   - 未返回的字段保持原值
    #   - 返回 {} 表示不修改任何状态
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def node_farewell(state: SimpleState) -> dict:
        """告别节点。"""
        print("[节点] 执行告别节点")
        return {"messages": ["再见！期待下次见面！"]}

    # 构建图
    graph_builder = StateGraph(SimpleState)

    # 添加节点
    graph_builder.add_node("greeting", node_greeting)
    graph_builder.add_node("farewell", node_farewell)

    # 添加边
    graph_builder.add_edge(START, "greeting")
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：START 和 END 哨兵值
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # START 和 END 是 LangGraph 的特殊节点（实际上是哨兵值）：
    #
    #   graph.add_edge(START, "greeting")   # 图从 greeting 节点开始
    #   graph.add_edge("farewell", END)      # farewell 执行后结束图
    #
    # 它们不是普通的字符串节点名，而是 LangGraph 内部用于标记
    # 图入口和出口的特殊标识符。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    graph_builder.add_edge("greeting", "farewell")
    graph_builder.add_edge("farewell", END)

    # 编译图
    graph = graph_builder.compile()

    # 运行图
    print("\n--- 执行图 ---")
    result = graph.invoke({"messages": []}, config={"callbacks": [langfuse_handler]})
    print(f"\n最终状态: {result}")

if __name__ == "__main__":
    example_1()
