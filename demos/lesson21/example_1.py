"""
Lesson 21 - 示例 1：StateBackend 临时存储
源文件: lesson21_deepagents_backends.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
import os
import json
import asyncio
from datetime import timedelta
from typing import Optional
from deepagents import create_deep_agent
from deepagents.backends import (
    StateBackend,
    FilesystemBackend,
    LocalShellBackend,
    StoreBackend,
    CompositeBackend,
)
from langgraph.store.memory import InMemoryStore
load_dotenv()
langfuse_handler = CallbackHandler()

def example_1():
    """
    示例 1：StateBackend 临时存储
    """
    print("\n===== 示例 1：StateBackend 临时存储 =====")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_deep_agent(
        model=model, system_prompt="你是一个测试助手，使用 StateBackend（默认）。", backend=StateBackend
    )

    config = {"configurable": {"thread_id": "state-backend-001"}, "callbacks": [langfuse_handler]}

    print("\n--- 测试：写入文件（StateBackend） ---")
    result = agent.invoke(
        {"messages": [("user", "当前目录写一个测试文件 test.txt，内容写'这是 StateBackend 测试'")]}, config=config
    )
    print(f"AI: {result['messages'][-1].content[:150]}...")
    print("\n--- 测试 2：列出目录内容 ---")
    result3 = agent.invoke({"messages": [("user", "列出当前目录下有哪些文件")]}, config=config)
    print(f"AI: {result3['messages'][-1].content[:150]}...")

if __name__ == "__main__":
    example_1()
