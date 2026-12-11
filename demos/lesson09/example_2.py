"""
Lesson 09 - 示例 2：多会话隔离
源文件: lesson09_short_term_memory.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_2():
    """
    示例 2：多会话隔离

    目标：掌握不同会话的记忆隔离
    知识点：
      - thread_id 隔离
      - 并发会话管理
      - 会话切换
    """
    print("\n===== 示例 2：多会话隔离 =====")

    checkpointer = InMemorySaver()
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：InMemorySaver
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangGraph 的内存检查点保存器。
    # 在内存中保存 Agent 的状态图，使多轮对话
    # 之间能保持上下文连续。
    #
    # 短期记忆 vs 长期记忆：
    #   短期记忆（InMemorySaver）：
    #     - 会话期间记住用户说的话
    #     - 进程重启后丢失
    #     - 适合：多轮对话、任务跟踪
    #
    #   长期记忆（Store，如 InMemoryStore/AsyncSqliteStore）：
    #     - 跨会话记住用户偏好
    #     - 可以持久化到磁盘
    #     - 适合：用户画像、历史记录、个性化
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.5)

    agent = create_agent(model=model, system_prompt="你是一个友好的助手。", checkpointer=checkpointer)

    # 会话 A：张三

    print("\n--- 会话 A：张三 ---")
    result_a1 = agent.invoke(
        {"messages": [("user", "我是张三，我喜欢编程")]},
        config={"configurable": {"thread_id": "user_zhangsan"}, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result_a1['messages'][-1].content}")

    # 会话 B：李四

    print("\n--- 会话 B：李四 ---")
    result_b1 = agent.invoke(
        {"messages": [("user", "我是李四，我喜欢音乐")]},
        config={"configurable": {"thread_id": "user_lisi"}, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result_b1['messages'][-1].content}")

    # 切换回会话 A（应该记得张三）
    print("\n--- 切换回会话 A：张三 ---")
    result_a2 = agent.invoke(
        {"messages": [("user", "我喜欢什么？")]},
        config={"configurable": {"thread_id": "user_zhangsan"}, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result_a2['messages'][-1].content}")

    # 切换到会话 B（应该记得李四）
    print("\n--- 切换到会话 B：李四 ---")
    result_b2 = agent.invoke(
        {"messages": [("user", "我喜欢什么？")]},
        config={"configurable": {"thread_id": "user_lisi"}, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result_b2['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
