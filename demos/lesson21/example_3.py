"""
Lesson 21 - 示例 3：FilesystemBackend 本地持久化
源文件: lesson21_deepagents_backends.py (example_3)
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

def example_3():
    """
    示例 3：FilesystemBackend 本地持久化
    """
    print("\n===== 示例 3：FilesystemBackend 本地持久化 =====")

    demo_dir = os.path.join(os.getcwd(), "deepagents_fs_demo")
    os.makedirs(demo_dir, exist_ok=True)

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_deep_agent(
        model=model,
        backend=FilesystemBackend(
            root_dir=demo_dir,
            virtual_mode=True,
            max_file_size_mb=10,
        ),
        system_prompt="你是一个文件管理助手。",
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # FilesystemBackend 参数详解
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 参数：
    #   root_dir: str | Path | None (默认：None)
    #     根目录路径。
    #     - None: 使用当前工作目录
    #     - str: 目录路径，如 "./project"
    #
    #   virtual_mode: bool | None (默认：None)
    #     虚拟文件系统模式（安全沙箱）。
    #
    #     【启用时 (True)】：
    #     - 路径逃逸防护：阻止 `..` 上级目录跳转，防止访问 root_dir 之外的文件
    #     - 特殊路径防护：阻止 `~` (家目录)、`/` (绝对路径根) 等快捷方式
    #     - 符号链接防护：阻止通过软链接访问外部目录
    #     - 路径规范化：所有路径会被规范化并限制在 root_dir 内
    #     - 错误提示：尝试访问外部路径时返回权限错误，而非抛出异常
    #
    #     【禁用时 (False)】：
    #     - Agent 可以访问文件系统任意路径
    #     - 存在安全风险：可能读取敏感文件（如 /etc/passwd、~/.ssh/id_rsa）
    #     - 仅在完全受信任的环境中使用
    #
    #     【使用建议】：
    #     - 生产环境/云端部署：必须启用 (True)
    #     - 本地开发测试：建议启用 (True)
    #     - 特殊需求（如需要访问多个目录）：禁用 (False) 但需配合其他安全措施
    #
    #   max_file_size_mb: int (默认：10)
    #     单文件最大大小（MB）。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # FilesystemBackend 支持的操作能力
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 文件读取 (read)
    #    - 按行读取，支持分页 (offset/limit)
    #    - 自动检测文本/二进制文件
    #    - 二进制文件返回 base64 编码
    #    - 文本文件默认 UTF-8 解码
    #
    # 2. 文件写入 (write)
    #    - 仅支持创建新文件（已存在文件会报错）
    #    - 自动创建父目录（如果不存在）
    #    - 防止符号链接攻击（O_NOFOLLOW 标志）
    #
    # 3. 文件编辑 (edit)
    #    - 字符串替换：指定 old_string → new_string
    #    - 支持单处替换（默认）或全部替换（replace_all=True）
    #    - 精确匹配：如果多处相同内容会报错，防止误改
    #    - 自动规范化行 endings（\r\n → \n）
    #
    # 4. 目录列表 (ls)
    #    - 列出指定目录下的文件和子目录
    #    - 非递归（只列一层）
    #    - 返回目录：is_dir=True, path 以 / 结尾
    #    - 返回文件：包含 size、modified_at 等元信息
    #
    # 5. 文本搜索 (grep)
    #    - 全文本内容搜索（字面匹配，非正则）
    #    - 优先使用 ripgrep（如果系统已安装）
    #    - 支持 glob 过滤文件名（如 "*.py"）
    #    - 返回：文件路径 + 行号 + 匹配文本
    #
    # 6. 文件匹配 (glob)
    #    - Glob 模式匹配文件名
    #    - 支持通配符：*、?、**（递归）、{}（多模式）
    #    - 示例："**/*.py" 匹配所有 Python 文件
    #    - 返回：文件路径 + 大小 + 修改时间
    #
    # 7. 文件上传 (upload_files)
    #    - 上传二进制文件到文件系统
    #    - 自动处理编码：文本→UTF-8，二进制→base64
    #
    # 8. 文件下载 (download_files)
    #    - 从文件系统下载文件
    #    - 返回 bytes 格式内容
    #
    # 不支持的操作：
    #   - ❌ 文件复制（需用 Shell 命令：cp source dest）
    #   - ❌ 文件移动/重命名（需用 Shell 命令：mv source dest）
    #   - ❌ 文件删除（需用 Shell 命令：rm file）
    #   - ❌ 目录创建（write 时会自动创建父目录）
    #   - ❌ 权限修改（需用 Shell 命令：chmod）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    config = {"configurable": {"thread_id": "fs-backend-001"}, "callbacks": [langfuse_handler]}

    print("\n--- 测试：创建和读取文件 ---")
    result = agent.invoke({"messages": [("user", "创建一个文件 hello.py，内容写'Hello, Deep Agents!'")]}, config=config)
    print(f"AI: {result['messages'][-1].content[:150]}...")
    print(f"\n[提示] 文件已保存到：{demo_dir}")

    print("\n--- 任务 2：本地复制 ---")
    result = agent.invoke(
        {"messages": [("user", "把hello.py，内容写复制到test2.py")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
