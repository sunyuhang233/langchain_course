"""
Lesson 12 - 示例 2：状态快照
源文件: lesson12_langgraph_advanced.py (example_2)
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

def example_2():
    """
    示例 2：状态快照

    目标：掌握状态快照
    知识点：
      - 检查点系统
      - 状态历史
    """
    print("\n===== 示例 2：时间旅行 - 状态快照 =====")

    from langgraph.checkpoint.memory import InMemorySaver

    class TimeTravelState(TypedDict):
        step: int
        data: str

    def step_1(state: TimeTravelState) -> dict:
        print("[步骤 1] 执行...")
        return {"step": 1, "data": "步骤 1 的结果"}

    def step_2(state: TimeTravelState) -> dict:
        print("[步骤 2] 执行...")
        return {"step": 2, "data": state["data"] + " + 步骤 2 的结果"}

    def step_3(state: TimeTravelState) -> dict:
        print("[步骤 3] 执行...")
        return {"step": 3, "data": state["data"] + " + 步骤 3 的结果"}

    # 构建图（带检查点）
    builder = StateGraph(TimeTravelState)
    builder.add_node("step1", step_1)
    builder.add_node("step2", step_2)
    builder.add_node("step3", step_3)

    builder.add_edge(START, "step1")
    builder.add_edge("step1", "step2")
    builder.add_edge("step2", "step3")
    builder.add_edge("step3", END)

    # 使用检查点保存状态
    checkpointer = InMemorySaver()
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：InMemorySaver
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangGraph 的检查点持久化机制。
    #
    # 没有 checkpointer:
    #   graph.invoke(...) → 状态丢失
    #
    # 有 checkpointer:
    #   graph.invoke(..., config={"configurable":
    #       {"thread_id": "abc"}})
    #   → 状态被保存，可用同一 thread_id 继续
    #
    # 常见实现：
    #   InMemorySaver: 内存（开发测试）
    #   AsyncSqliteStore: SQLite（生产）
    #   PostgresSaver: PostgreSQL（生产）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    graph = builder.compile(checkpointer=checkpointer)

    # 执行图
    config = {"configurable": {"thread_id": "time_travel_001"}}
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：thread_id
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # thread_id 是会话的唯一标识。
    # Checkpointer 用它来区分不同会话的状态。
    #
    #   thread_id="user_A" → 保存/读取用户 A 的状态
    #   thread_id="user_B" → 保存/读取用户 B 的状态
    #
    # 如果不提供 thread_id：
    #   → Checkpointer 无法知道保存哪个会话的状态
    #   → 可能报错，或使用默认 thread_id（行为不确定）
    #   → 总是显式提供 thread_id 是最佳实践
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- 执行图 ---")
    result = graph.invoke({"step": 0, "data": "初始数据"}, config={**config, "callbacks": [langfuse_handler]})
    print(f"最终结果: {result['data']}")

    # 查看历史

    states = list(graph.get_state_history(config))
    print(f"\n--- 状态历史 ---\n{states}")
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：get_state_history
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 返回该 thread_id 下所有历史 checkpoint 的迭代器。
    #
    #   history = list(graph.get_state_history(config))
    #   for snap in history:
    #       print(snap.values)  # 该步骤的完整状态
    #
    # 每个快照包含：
    #   - values: 该步骤的完整状态字典
    #   - next:   下一步要执行的节点名
    #   - metadata: 执行元信息（时间戳等）
    #
    # 可用于审计、调试、或回溯到任意步骤
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    for i, state in enumerate(states):
        print(f"状态 {i}: step={state.values.get('step')}, data={state.values.get('data', '')}")

if __name__ == "__main__":
    example_2()
