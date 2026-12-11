"""
Lesson 12 - 示例 5：update_state 恢复执行
源文件: lesson12_langgraph_advanced.py (example_5)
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

def example_5():
    """
    示例 5：update_state 恢复执行

    目标：掌握使用 update_state 修改状态并恢复执行
    知识点：
      - update_state 修改 checkpoint 状态
      - invoke(None, config) 从暂停点继续
      - 状态检查与修正
    """
    print("\n===== 示例 5：update_state 恢复执行 =====")

    class EditState(TypedDict):
        draft: str
        review_comment: str
        final_content: str

    def write_draft(state: EditState) -> dict:
        """编写初稿。"""
        print("[编写] 正在编写内容...")
        return {"draft": "这是一份初稿，需要审核修改"}

    def review_draft(state: EditState) -> dict:
        """审核初稿。"""
        comment = state.get("review_comment", "")
        if comment:
            print(f"[审核] 审核意见: {comment}")
            return {"final_content": f"审核后的内容: {state['draft']} (已根据意见修改)"}
        else:
            print("[审核] 无审核意见，等待人工修改")
            return {"final_content": state["draft"]}

    def finalize(state: EditState) -> dict:
        """定稿。"""
        print(f"[定稿] 最终内容: {state['final_content']}")
        return {"final_content": state["final_content"]}

    # 构建图
    builder = StateGraph(EditState)
    builder.add_node("write", write_draft)
    builder.add_node("review", review_draft)
    builder.add_node("finalize", finalize)

    builder.add_edge(START, "write")
    builder.add_edge("write", "review")
    builder.add_edge("review", "finalize")
    builder.add_edge("finalize", END)

    # 使用 interrupt_before 在审核节点前暂停
    checkpointer = InMemorySaver()
    graph = builder.compile(checkpointer=checkpointer, interrupt_before=["review"])

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # update_state 用法
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # update_state 用于在暂停后修改图的状态。
    #
    # 工作流程:
    #   1. graph.invoke(input, config) → 执行到中断点暂停
    #   2. graph.update_state(config, {"field": "new_value"})
    #      → 修改当前 checkpoint 的状态
    #   3. graph.invoke(None, config)
    #      → 从暂停点继续，使用修改后的状态
    #
    # 典型场景:
    #   - 人工编辑内容
    #   - 修正错误数据
    #   - 注入额外信息
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    config = {"configurable": {"thread_id": "edit_session_001"}, "callbacks": [langfuse_handler]}

    # 首次执行：在 review 节点前暂停
    print("\n--- 步骤 1：编写初稿 ---")
    result = graph.invoke(
        {"draft": "", "review_comment": "", "final_content": ""},
        config=config,
    )
    print(f"初稿内容: {result['draft']}")

    # 等待用户审核决定
    print("\n--- 步骤 2：人工审核 ---")
    print(f"📋 当前初稿: {result['draft']}")
    choice = input("是否审核通过？(y/n, 默认 y): ").strip().lower()

    if choice == "" or choice == "y":
        # 审核通过：提供修改意见
        print("\n✅ 审核通过")
        comment = input("请输入修改意见（直接回车跳过）: ").strip()
        if comment:
            print(f"修改意见: {comment}")
            # 修改审核意见和初稿
            graph.update_state(
                config,
                {
                    "review_comment": comment,
                    "draft": f"{result['draft']}（已根据审核意见修改）",
                },
            )
        else:
            print("无修改意见，直接通过")
            # 只标记通过，不修改内容
            graph.update_state(
                config,
                {"review_comment": "审核通过，无需修改"},
            )
    else:
        # 审核不通过：打回重写
        print("\n❌ 审核不通过，需要重写")
        comment = input("请输入打回原因: ").strip()
        # 修改初稿为打回状态
        graph.update_state(
            config,
            {
                "review_comment": f"打回: {comment or '内容不符合要求'}",
                "draft": "初稿已打回，需要重新编写",
            },
        )

    # 继续执行：使用 None 表示从暂停点继续
    print("\n--- 步骤 3：继续执行 ---")
    result = graph.invoke(None, config=config)
    print(f"最终内容: {result['final_content']}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # update_state vs Command(resume=...) 区别
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 两者都能实现"修改状态并继续"，但适用场景不同：
    #
    # update_state + invoke(None, config):
    #   ├─ 适用: interrupt_before=["node"] 暂停
    #   ├─ 作用: 修改 checkpoint 状态值
    #   ├─ 继续: invoke(None, config) 从暂停点继续
    #   └─ 特点: 不传值给节点，节点读取修改后的状态
    #
    # invoke(Command(resume=value), config):
    #   ├─ 适用: interrupt() 函数暂停
    #   ├─ 作用: value 成为 interrupt() 的返回值
    #   ├─ 继续: 节点从 interrupt() 返回处继续
    #   └─ 特点: 直接传值给 interrupt() 调用
    #
    # 简单记忆:
    #   interrupt_before → update_state → invoke(None)
    #   interrupt()      → Command(resume=value)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 演示：查看状态历史
    print("\n--- 状态历史（按执行顺序） ---")
    states = list(graph.get_state_history(config))
    states.reverse()  # 按时间正序显示
    for i, state in enumerate(states):
        draft = state.values.get("draft", "")
        final = state.values.get("final_content", "")
        node = state.metadata.get("step", "?")
        print(f"Checkpoint {i} (step={node}):")
        print(f"  draft: {draft or '(空)'}")
        print(f"  final_content: {final or '(空)'}")

if __name__ == "__main__":
    example_5()
