"""
Lesson 12 - 示例 1：子图 - 图嵌套
源文件: lesson12_langgraph_advanced.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt
from typing import TypedDict, Annotated, List
import operator
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_1():
    """
    示例 1：子图 - 图嵌套

    目标：理解子图的概念和使用
    知识点：
      - 创建子图
      - 子图与主图集成
      - 状态隔离与传递
    """
    print("\n===== 示例 1：子图 - 图嵌套 =====")

    # 子图状态
    class SubGraphState(TypedDict):
        input_data: str
        sub_result: str

    # 主图状态
    class MainState(TypedDict):
        input_data: str
        final_result: str

    # 构建子图
    def sub_process(state: SubGraphState) -> dict:
        """子图处理节点。"""
        print("  [子图] 处理中...")
        return {"sub_result": f"子图处理结果: 处理了 '{state['input_data']}'"}

    subgraph = StateGraph(SubGraphState)
    subgraph.add_node("process", sub_process)

    subgraph.add_edge(START, "process")
    subgraph.add_edge("process", END)

    # 子图编译
    compiled_subgraph = subgraph.compile()

    # 构建主图
    def main_node(state: MainState) -> dict:
        """主图节点，调用子图。"""
        print("[主图] 调用子图...")
        result = compiled_subgraph.invoke({"input_data": state["input_data"]}, config={"callbacks": [langfuse_handler]})
        return {"final_result": result["sub_result"]}

    main_graph = StateGraph(MainState)
    main_graph.add_node("process_node", main_node)

    main_graph.add_edge(START, "process_node")
    main_graph.add_edge("process_node", END)

    graph = main_graph.compile()

    # 运行
    print("\n--- 测试：主图调用子图 ---")
    result = graph.invoke({"input_data": "测试数据", "final_result": ""}, config={"callbacks": [langfuse_handler]})
    print(f"最终结果: {result['final_result']}")

if __name__ == "__main__":
    example_1()
