"""
Lesson 13 - 示例 2：流式输出 - astream
源文件: lesson13_langgraph_streaming.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from dotenv import load_dotenv
import asyncio
load_dotenv()
langfuse_handler = CallbackHandler()
DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"

def example_2():
    """
    示例 2：流式输出 - astream

    目标：掌握 LangGraph 的流式输出能力
    知识点：
      - stream() 同步流式
      - stream_mode 参数详解
      - 实时获取生成内容
    """
    print("\n===== 示例 2：流式输出 - astream =====")

    from langchain.agents import create_agent
    from langchain.tools import tool

    @tool
    def write_essay(topic: str) -> str:
        """
        根据主题写一篇文章摘要。

        参数:
            topic: 文章主题

        返回:
            文章摘要内容
        """
        essay_db = {
            "人工智能": (
                "人工智能（AI）是计算机科学的一个分支，旨在创建能够执行通常需要人类智能的任务的系统。\n"
                "近年来，深度学习技术的突破使 AI 在图像识别、自然语言处理和游戏等领域取得了显著成就。\n"
                "当前，大语言模型（LLM）正在改变人机交互方式，成为生产力的重要工具。\n"
                "未来，AI 将在医疗、教育、交通等领域发挥更大作用。"
            ),
            "气候变化": (
                "气候变化是当今世界面临的最大挑战之一。\n"
                "全球变暖导致极端天气频发、海平面上升和生态系统破坏。\n"
                "国际社会正在通过减少碳排放、发展可再生能源等方式应对这一挑战。\n"
                "每个人的行动都对减缓气候变化有重要意义。"
            ),
        }
        return essay_db.get(topic, f"关于 '{topic}' 的摘要：这是一个重要的话题，值得深入研究和讨论。")

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.5)

    # 创建 Agent
    agent = create_agent(
        model=model,
        tools=[write_essay],
        system_prompt="你是一个写作助手，帮助用户撰写文章摘要。",
    )

    # 同步流式输出
    print("\n--- 同步流式输出 ---")
    print("用户: 帮我写一篇关于人工智能的摘要")
    print("\nAI: ", end="", flush=True)

    # 使用 stream() 方法进行流式输出
    # stream_mode="messages" 按 token 流式输出（真正的逐字显示）
    first_chunk = True  # 标记是否是第一个 chunk
    for chunk in agent.stream(
        {"messages": [("user", "帮我写一篇关于人工智能的摘要")]},
        stream_mode="messages",
        config={"callbacks": [langfuse_handler]},
    ):
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：stream_mode="messages"
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # stream_mode 参数决定流式输出的粒度：
        #
        #   "values"     → 每次输出完整的状态快照（默认）
        #   "updates"    → 每次输出状态的增量更新
        #   "messages"   → 按 token 流式输出（真正的逐字显示）
        #   "debug"      → 输出调试信息
        #
        # "messages" 模式最适合前端实时显示，因为它是逐字推送的。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        if first_chunk:
            print(f"\n\nchunk: {chunk}")
            first_chunk = False

        msg = chunk[0]
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：chunk["data"][0] 访问模式
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 在 stream_mode="messages" 模式下，chunk 的结构是：
        #
        #   {
        #     "data": [message_object],    # 消息对象列表
        #     "event": "on_chat_model_stream",
        #     "metadata": {...}
        #   }
        #
        # chunk["data"] 是一个列表，包含一个消息对象。
        # chunk["data"][0] 取出第一个（也是唯一一个）消息对象。
        # 然后通过 msg.content 获取实际的文本内容。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        if msg.content:
            print(msg.content, end="", flush=True)

    print("\n\n--- 流式输出完成 ---")

    # 使用 stream_mode="messages" 获取更细粒度的流
    print("\n--- 使用 messages 模式的流式输出 ---")
    print("用户: 写一下气候变化的摘要")
    print("\nAI: ", end="", flush=True)

    first_chunk = True  # 标记是否是第一个 chunk
    for chunk in agent.stream(
        {"messages": [("user", "写一下气候变化的摘要")]},
        stream_mode="messages",
        version="v2",
        config={"callbacks": [langfuse_handler]},
    ):
        if first_chunk:
            print(f"\n\nchunk: {chunk}")
            first_chunk = False

        msg = chunk["data"][0]
        if msg.content:
            print(msg.content, end="", flush=True)

    print("\n\n--- messages 模式流式输出完成 ---")

if __name__ == "__main__":
    example_2()
