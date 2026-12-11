"""
Lesson 12 - 示例 6：时间旅行 - 状态回滚
源文件: lesson12_langgraph_advanced.py (example_6)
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

def example_6():
    """
    示例 6：时间旅行 - 状态回滚

    目标：掌握使用 update_state 回滚到历史 checkpoint
    知识点：
      - get_state_history 查看历史状态
      - 获取指定 checkpoint 的 ID
      - update_state 指定 checkpoint 回滚
      - 从回滚点重新执行
    """
    print("\n===== 示例 6：时间旅行 - 状态回滚 =====")

    class TravelState(TypedDict):
        step: int
        data: str
        result: str

    def step_a(state: TravelState) -> dict:
        """步骤 A。"""
        print("[步骤 A] 处理数据...")
        return {"step": 1, "data": "步骤 A 的结果"}

    def step_b(state: TravelState) -> dict:
        """步骤 B。"""
        print("[步骤 B] 继续处理...")
        return {"step": 2, "data": f"{state['data']} → 步骤 B 的结果"}

    def step_c(state: TravelState) -> dict:
        """步骤 C。"""
        print("[步骤 C] 最终处理...")
        return {"step": 3, "result": f"{state['data']} → 步骤 C 的结果"}

    # 构建图
    builder = StateGraph(TravelState)
    builder.add_node("a", step_a)
    builder.add_node("b", step_b)
    builder.add_node("c", step_c)

    builder.add_edge(START, "a")
    builder.add_edge("a", "b")
    builder.add_edge("b", "c")
    builder.add_edge("c", END)

    checkpointer = InMemorySaver()
    graph = builder.compile(checkpointer=checkpointer)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 时间旅行（状态回滚）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangGraph 保存了每个节点执行后的 checkpoint。
    # 通过 update_state 可以回滚到任意 checkpoint，
    # 并从该点重新执行图。
    #
    # 步骤:
    #   1. 完整执行图，生成多个 checkpoint
    #   2. 使用 get_state_history 查看历史
    #   3. 选择要回滚的 checkpoint
    #   4. 使用 update_state 回滚到该 checkpoint
    #   5. 从回滚点重新执行
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    config = {"configurable": {"thread_id": "travel_001"}, "callbacks": [langfuse_handler]}

    # 首次执行：完整运行
    print("\n--- 首次执行：完整运行 ---")
    result = graph.invoke({"step": 0, "data": "初始数据", "result": ""}, config=config)
    print(f"最终结果: {result['result']}")

    # 查看状态历史
    print("\n--- 状态历史 ---")
    states = list(graph.get_state_history(config))

    print(f"最终状态历史: {states}")

    states.reverse()  # 按时间正序
    for i, state in enumerate(states):
        # print(f"最终状态: {state}")
        step = state.values.get("step", "?")
        data = state.values.get("data", "")
        result_val = state.values.get("result", "")
        print(f"Checkpoint {i}: step={step}, data={data if data else '(空)'}")
        if result_val:
            print(f"  result={result_val}")

    # 选择要回滚的 checkpoint（回滚到步骤 A 之后）
    checkpoint_to_rollback = states[2]  # 步骤 A 完成后的状态
    print(f"\n--- 回滚到 Checkpoint 2（步骤 A 完成后） ---")
    print(f"回滚时状态: step={checkpoint_to_rollback.values['step']}, data={checkpoint_to_rollback.values['data']}")

    # 回滚并修改数据（模拟重新处理）
    print("\n--- 回滚到 Checkpoint 2 并修改数据 ---")
    # 可以一步完成：回滚到节点 A 之后，同时设置新数据
    graph.update_state(
        config,
        {
            "step": checkpoint_to_rollback.values["step"],
            "data": "修改后的数据",  # 直接用新数据，而不是历史数据
        },
        as_node="a",  # 指定回滚的节点，从该节点之后继续执行
    )

    # 查看当前状态位置
    current_state = graph.get_state(config)
    print(f"修改数据后当前状态: step={current_state.values.get('step')}, data={current_state.values.get('data')}")
    print(f"下一个要执行的节点: {current_state.next}")

    # 从回滚点重新执行
    print("\n--- 从回滚点重新执行 ---")
    result2 = graph.invoke(None, config=config)
    print(f"重新执行结果: {result2}")

if __name__ == "__main__":
    example_6()
