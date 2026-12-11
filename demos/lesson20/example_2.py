"""
Lesson 20 - 示例 2：内置文件系统工具
源文件: lesson20_deepagents_overview.py (example_2)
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

def example_2():
    """
    示例 2：内置文件系统工具

    目标：掌握 Deep Agents 的内置文件操作能力
    知识点：
      - ls: 列出目录内容
      - read_file: 读取文件
      - write_file: 写入文件
      - edit_file: 编辑文件
      - glob: 文件搜索
      - grep: 内容搜索
      - Checkpointer 保持文件状态
    """
    print("\n===== 示例 2：内置文件系统工具 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Deep Agents 内置文件工具详解
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 无需手动定义，自动可用：
    #
    # 1. ls(path: str) → str
    #    列出目录内容，类似 `ls -la`
    #
    # 2. read_file(path: str) → str
    #    读取文件完整内容
    #
    # 3. write_file(path: str, content: str) → str
    #    写入文件（创建或覆盖）
    #
    # 4. edit_file(path: str, edits: list) → str
    #    编辑文件，支持多处修改
    #
    # 5. glob(pattern: str) → list
    #    通配符搜索文件路径
    #
    # 6. grep(query: str, path: str = None) → list
    #    在文件中搜索关键词
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Checkpointer：跨 invoke 保持文件状态
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # StateBackend 需要配合 Checkpointer 才能在多次 invoke 之间
    # 保持文件状态。MemorySaver 是内存中的 Checkpointer，
    # 适合开发和测试，程序重启后数据丢失。
    #
    # 生产环境使用：
    #   - PostgresSaver: PostgreSQL 持久化
    #   - RedisSaver: Redis 持久化
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 创建 Checkpointer，跨 invoke 保持文件状态
    checkpointer = InMemorySaver()

    agent = create_deep_agent(
        model=model,
        checkpointer=checkpointer,  # 添加 Checkpointer
        system_prompt="""你是一个文件管理助手。
你内置了文件操作工具（ls, read_file, write_file, edit_file, glob, grep）。
请帮助用户管理文件，并说明每一步操作。""",
    )

    config = {"configurable": {"thread_id": "fs-demo-001"}, "callbacks": [langfuse_handler]}

    # 测试 1：列出目录
    print("\n--- 测试 1：列出当前目录内容 ---")
    result1 = agent.invoke({"messages": [("user", "列出当前目录下有哪些文件")]}, config=config)
    print(f"AI: {result1['messages'][-1].content[:200]}...")

    # 测试 2：写入文件
    print("\n--- 测试 2：写入文件 ---")
    result2 = agent.invoke(
        {"messages": [("user", "创建一个文件 hello.txt，内容写'Hello, Deep Agents! 这是文件测试。'")]}, config=config
    )
    print(f"AI: {result2['messages'][-1].content[:150]}...")

    # 测试 3：读取文件
    print("\n--- 测试 3：读取刚创建的文件 ---")
    result3 = agent.invoke({"messages": [("user", "读取 hello.txt 的内容")]}, config=config)
    print(f"AI: {result3['messages'][-1].content[:150]}...")

    # 测试 4：再次列出目录确认文件存在
    print("\n--- 测试 4：再次列出目录确认文件存在 ---")
    result4 = agent.invoke({"messages": [("user", "再次列出目录下有哪些文件")]}, config=config)
    print(f"AI: {result4['messages'][-1].content[:200]}...")

if __name__ == "__main__":
    example_2()
