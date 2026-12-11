"""
Lesson 21 - 示例 8：CompositeBackend 组合使用
源文件: lesson21_deepagents_backends.py (example_8)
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

def example_8():
    """
    示例 8：CompositeBackend 组合使用
    """
    print("\n===== 示例 8：CompositeBackend 组合使用 =====")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # composite_backend = CompositeBackend(
    #     default=StateBackend(),
    #     routes={
    #         "/persistent/": FilesystemBackend(root_dir=demo_dir, virtual_mode=True),
    #     },
    # )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # CompositeBackend 参数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #   default: BackendProtocol
    #     默认 backend。
    #
    #   routes: dict[str, BackendProtocol]
    #     路径前缀到 backend 的映射。
    #     更长路径前缀优先匹配。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    from daytona import Daytona, DaytonaConfig
    from langchain_daytona import DaytonaSandbox

    demo_dir = os.path.join(os.getcwd(), "deepagents_composite_demo")
    os.makedirs(demo_dir, exist_ok=True)

    # config = DaytonaConfig(api_key=os.getenv("DAYTONA_API_KEY"), api_url=os.getenv("DAYTONA_API_URL"))
    # 1. 创建 Daytona 客户端（会自动读取环境变量）
    # daytona_client = Daytona(config)

    # 2. 创建沙箱实例
    # sandbox = daytona_client.get("e92efcb1-daf1-4c64-aa94-b82f0725dd17")
    # sandbox = daytona_client.create()
    # 3. 包装为 Deep Agent 后端
    # daytona_backend = DaytonaSandbox(sandbox=sandbox)

    from lesson21_OpenSandboxBackend import OpenSandboxBackend

    daytona_backend = OpenSandboxBackend(
        image="python:3.12-slim",
        timeout_minutes=10,
    )

    composite_backend = CompositeBackend(
        default=daytona_backend,
        routes={
            "/local/": FilesystemBackend(root_dir=demo_dir, virtual_mode=True),
        },
    )
    agent = create_deep_agent(
        model=model,
        backend=composite_backend,
        system_prompt="""你是一个文件管理助手，可以访问两种存储空间：
1. /local/本地目录。
2. 其他目录-沙箱的隔离环境。
**所有 Shell 命令 / 运行脚本**：必须且只能在沙箱环境中执行（使用 `execute` 工具）。绝对禁止在本地执行任何 shell 命令。
**需要运行本地文件时**：先使用 `read_file` 读取 `/local/` 下的文件内容，然后使用 `write_file` 将内容写入沙箱中的某个路径（例如 `/work_dir/copied.py`），最后在沙箱中执行该文件。""",
    )

    config = {"configurable": {"thread_id": "composite-backend-001"}, "callbacks": [langfuse_handler]}

    result = agent.invoke(
        {"messages": [("user", "在 /work_dir 目录下创建 hello.py，内容是打印 'Hello你好啊'")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

    print("\n--- 任务 2：运行脚本 ---")
    result = agent.invoke(
        {"messages": [("user", "运行 /work_dir/hello.py")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

    print("\n--- 任务 3：列出/work_dir 目录 ---")
    result = agent.invoke(
        {"messages": [("user", "列出/work_dir目录下的所有文件")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

    print("\n--- 任务 4：删除沙箱文件 ---")
    result = agent.invoke(
        {"messages": [("user", "删除/work_dir目录下的所有文件")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print(
        "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━任务 4：本地Filesystem测试━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )
    result = agent.invoke(
        {
            "messages": [
                ("user", "在 /local/ 目录下创建一个名为 'local_test.py' 的文件，内容为打印 '你啊啊啊好deepagents'。")
            ]
        },
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")
    print("\n--- 任务 5：编辑脚本 ---")
    result = agent.invoke(
        {"messages": [("user", "修改/local/local_test.py，内容修改为 'Hello 修改了'")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

    print("\n--- 任务 6：列出 目录 ---")
    result = agent.invoke(
        {"messages": [("user", "列出 /local 目录下的所有文件")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

    print("\n--- 任务 8：本地复制到沙箱运行 ---")
    result = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    "运行 /local 目录下的local_test.py",
                )
            ]
        },
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_8()
