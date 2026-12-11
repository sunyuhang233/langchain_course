"""
Lesson 21 - 示例 4：LocalShellBackend 本地 Shell
源文件: lesson21_deepagents_backends.py (example_4)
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

def example_4():
    """
    示例 4：LocalShellBackend 本地 Shell
    """
    print("\n===== 示例 4：LocalShellBackend 本地 Shell =====")

    demo_dir = os.path.join(os.getcwd(), "deepagents_shell_demo")
    os.makedirs(demo_dir, exist_ok=True)

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_deep_agent(
        model=model,
        backend=LocalShellBackend(
            root_dir=demo_dir,
            virtual_mode=True,
            timeout=120,
            max_output_bytes=100000,
            env={"PATH": os.environ.get("PATH", "/usr/bin:/bin")},
            inherit_env=False,
        ),
        system_prompt="你是一个 Shell 助手。",
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LocalShellBackend 参数详解
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 参数：
    #   root_dir: str | Path | None (默认：None)
    #     根目录路径。
    #     ⚠️ 注意：仅限制文件操作（read/write/ls），Shell 命令可绕过此限制！
    #     例如：`cat /etc/passwd` 仍可执行，但 `agent.read("/etc/passwd")` 会被阻止。
    #
    #   virtual_mode: bool | None (默认：None)
    #     虚拟文件系统模式。
    #     ⚠️ 注意：仅对文件操作（read/write/ls/glob）生效，Shell 命令不受此限制！
    #
    #     【重要区别】：
    #     - 文件操作受限：agent.write("/tmp/x.txt") 会被限制在 root_dir 内
    #     - Shell 命令自由：`echo x > /tmp/x.txt` 可以写入任意位置
    #
    #     原因：Shell 命令通过 subprocess 直接执行，无法被路径限制。
    #     如需真正的沙箱隔离，请使用 SandboxBackend
    #
    #   timeout: int (默认：120)
    #     命令超时时间（秒）。超时后命令会被终止。
    #
    #   max_output_bytes: int (默认：100000)
    #     命令输出最大字节数。超过部分会被截断。
    #
    #   env: dict[str, str] | None (默认：None)
    #     自定义环境变量。建议只设置必要的 PATH。
    #
    #   inherit_env: bool (默认：False)
    #     是否继承父进程环境变量。
    #     ⚠️ 警告：设为 True 可能暴露敏感信息（如 API_KEY、数据库密码等）！
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 安全警告：
    #   - Agent 可执行任意 Shell 命令，包括：rm -rf、curl | bash、nc 反弹 shell 等
    #   - 无容器隔离，可直接访问宿主机文件系统
    #   - 无资源限制，可能耗尽 CPU/内存
    #   - 仅在完全受信任的环境中使用（如本地开发）
    #   - 生产环境必须使用 SandboxBackend（Docker 容器隔离）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    config = {"configurable": {"thread_id": "shell-backend-001"}, "callbacks": [langfuse_handler]}

    print("\n--- 测试：执行命令 ---")
    result = agent.invoke({"messages": [("user", "列出当前目录下的文件")]}, config=config)
    print(f"AI: {result['messages'][-1].content}")
    print("\n[警告] LocalShellBackend 无沙箱保护，生产环境请使用 SandboxBackend。")

if __name__ == "__main__":
    example_4()
