"""
Lesson 09 - 示例 1：基础记忆 - 多轮对话
源文件: lesson09_short_term_memory.py (example_1)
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

def example_1():
    """
    示例 1：基础记忆 - 多轮对话

    目标：理解短期记忆的基本用法
    知识点：
      - InMemorySaver 的使用
      - thread_id 的作用
      - 对话连续性
    """
    print("\n===== 示例 1：基础记忆 - 多轮对话 =====")

    # 创建记忆管理器
    checkpointer = InMemorySaver()
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：InMemorySaver
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangGraph 的内存检查点保存器。
    # 在内存中保存 Agent 的状态图，使多轮对话
    # 之间能保持上下文连续。
    #
    # 注意：数据存在内存中，进程退出后丢失。
    # 适合短期记忆（会话内），不适合长期记忆。
    # 生产环境应使用 AsyncSqliteStore 或 PostgresSaver。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.5)

    # 创建带记忆的 Agent
    agent = create_agent(model=model, system_prompt="你是一个聊天助手，记住我们聊过的内容。", checkpointer=checkpointer)
    #                                                                             └─ checkpointer= 参数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：checkpointer= 参数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # create_agent 的可选参数，用于启用状态持久化。
    #
    # 没有 checkpointer 时：
    #   → 每次 invoke() 都是独立的，Agent 不记得上次说了什么
    #   → Agent 的状态在 invoke() 返回后完全丢失
    #
    # 有 checkpointer 时：
    #   → Agent 的状态被保存到一个"检查点"中
    #   → 下次用同一个 thread_id 调用时，从上次停止的地方继续
    #   → 多轮对话之间 Agent 能记住上下文
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 使用相同的 thread_id 保持对话连续
    config = {"configurable": {"thread_id": "chat_001"}}
    #                                    └─ thread_id
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：thread_id
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 会话的"身份证号"。
    #
    #   - 同一个 thread_id → 同一会话 → 共享状态
    #   - 不同 thread_id → 不同会话 → 状态隔离
    #
    # 为什么是 {"configurable": {"thread_id": ...}} 这种嵌套结构？
    #   → config 是 LangGraph 的统一运行时配置
    #   → "configurable" 是一个命名空间，里面可以放各种运行时参数
    #   → 除了 thread_id，还可以有其他自定义参数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- 第一轮对话 ---")
    result1 = agent.invoke(
        {"messages": [("user", "我叫张三，今年 28 岁")]},
        config={"configurable": {"thread_id": "chat_001"}, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 第二轮对话（AI 应该记住名字）---")
    result2 = agent.invoke(
        {"messages": [("user", "你还记得我叫什么吗？")]},
        config={"configurable": {"thread_id": "chat_001"}, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
