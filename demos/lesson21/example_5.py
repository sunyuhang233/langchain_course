"""
Lesson 21 - 示例 5：SandboxBackend 沙箱隔离
源文件: lesson21_deepagents_backends.py (example_5)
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

def example_5():
    """
    示例 5：SandboxBackend 沙箱隔离
    """
    print("\n===== 示例 5：SandboxBackend 沙箱隔离 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 沙箱方案分为两大类
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # 1. 云端 API 沙箱
    #    - LangSmith Sandbox（推荐用于生产）
    #    - Modal Sandbox（GPU/TPU 需求）
    #
    # 2. 本地 Docker 沙箱
    #    - 本地 Docker（推荐用于开发）
    #    - 自托管 K8s（推荐用于企业）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    from langchain.chat_models import init_chat_model
    from deepagents import create_deep_agent
    from daytona import Daytona, DaytonaConfig
    from langchain_daytona import DaytonaSandbox

    config = DaytonaConfig(api_key=os.getenv("DAYTONA_API_KEY"), api_url=os.getenv("DAYTONA_API_URL"))
    # 1. 创建 Daytona 客户端（会自动读取环境变量）
    daytona_client = Daytona(config)

    # 2. 创建沙箱实例
    # sandbox = daytona_client.get("e92efcb1-daf1-4c64-aa94-b82f0725dd17")
    sandbox = daytona_client.create()
    # 3. 包装为 Deep Agent 后端
    backend = DaytonaSandbox(sandbox=sandbox)

    # 4. 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 5. 创建 Agent
    agent = create_deep_agent(
        model=model, backend=backend, system_prompt="你是一个安全的编程助手，可以在沙箱中执行代码。"
    )

    # 6. 执行任务
    result = agent.invoke(
        {"messages": [("user", "写/tmp/py/test.py， 内容是：计算 1+2+...+100。并运行它")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(result["messages"][-1].content)

    result = agent.invoke(
        {"messages": [("user", "读/tmp/py/test.py的内容是什么，并列出文件路径")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(result["messages"][-1].content)

    # 7. 清理沙箱（重要！）
    daytona_client.stop(sandbox)

if __name__ == "__main__":
    example_5()
