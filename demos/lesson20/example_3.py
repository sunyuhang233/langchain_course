"""
Lesson 20 - 示例 3：内置规划工具 write_todos
源文件: lesson20_deepagents_overview.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from deepagents import create_deep_agent
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：内置规划工具 write_todos

    目标：掌握 Deep Agents 的任务规划能力
    知识点：
      - write_todos 工具的使用
      - 任务分解和跟踪
      - 任务状态管理（pending/in_progress/completed）
    """
    print("\n===== 示例 3：内置规划工具 write_todos =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # write_todos: 深度 Agent 的核心规划工具
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 这是 Deep Agents 区别于普通 Agent 的关键特性。
    #
    # 功能：
    #   1. 创建待办事项列表
    #   2. 更新任务状态（pending → in_progress → completed）
    #   3. 跟踪复杂任务的进度
    #
    # 任务结构：
    #   {
    #       "id": 1,
    #       "content": "研究 LangChain 架构",
    #       "status": "completed"
    #   }
    #
    # 使用场景：
    #   - 多步骤研究任务
    #   - 报告撰写
    #   - 数据分析流程
    #   - 任何需要分解的复杂任务
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建 Checkpointer，跨 invoke 保持任务状态

    agent = create_deep_agent(
        model=model,
        system_prompt="""你是一个研究规划助手。
你内置了 write_todos 工具，用于分解和跟踪复杂任务。
面对复杂请求时，先创建待办列表，然后逐项完成。""",
    )

    config = {"callbacks": [langfuse_handler]}

    # 复杂任务演示：深度研究
    print("\n--- 复杂任务：深度研究 LangChain 生态系统 ---")
    #     result = agent.invoke(
    #         {
    #             "messages": [
    #                 (
    #                     "user",
    #                     """帮我做一次 LangChain 生态系统的深度研究，包括：
    # 1. LangChain 核心组件
    # 2. LangGraph 的特点
    # 3. Deep Agents 的定位
    # 4. 三者的关系和适用场景

    # 请系统性地完成研究，并给出清晰的总结。""",
    #                 )
    #             ]
    #         },
    #         config=config,
    #     )

    #     print(f"\n研究结果（摘要）:\n{result['messages'][-1].content[:500]}...")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 观察：Deep Agent 会自动：
    #   1. 调用 write_todos 创建任务列表
    #   2. 逐项标记任务为 in_progress → completed
    #   3. 可能使用 write_file 保存研究笔记
    #   4. 最终汇总输出完整报告
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    result = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    """帮我做一次 国内漫剧 的深度研究，包括收入、支出成本、现状、是否值得入局

请系统性地完成研究，并给出清晰的总结。""",
                )
            ]
        },
        config=config,
    )
    print(f"\n研究结果（摘要）:\n{result['messages'][-1].content[:500]}...")

if __name__ == "__main__":
    example_3()
