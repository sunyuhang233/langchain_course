"""
Lesson 25 - 示例 1：ACP 协议 - 将 Deep Agent 暴露给 IDE
源文件: lesson25_deepagents_acp_mcp.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.agents import create_agent
from dotenv import load_dotenv
import asyncio
from langchain.chat_models import init_chat_model
import os
from langfuse.langchain import CallbackHandler
load_dotenv()
langfuse_handler = CallbackHandler()
model = init_chat_model("glm-5", model_provider="openai", temperature=0.3)

def example_1():
    """
    示例 1：ACP 协议 - 将 Deep Agent 暴露给 IDE

    目标：掌握 ACP 的核心概念与服务端配置
    知识点：
      - ACP 协议简介（Agent Client Protocol）
      - AgentServerACP 服务器类
      - stdio 通信模式
      - IDE 集成配置（Zed/VS Code/JetBrains）
    """
    print("\n===== 示例 1：ACP 协议 - Deep Agent 与 IDE 集成 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ACP 协议核心概念
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ACP（Agent Client Protocol）是 LangChain 提供的协议，用于：
    #
    # 1. 标准化通信
    #    - 将 Deep Agent 暴露给代码编辑器/IDE
    #    - 代理与编辑器之间的标准化交互
    #    - 支持项目上下文注入和状态更新
    #
    # 2. 适用场景
    #    - 专为"代理-编辑器"集成设计
    #    - 若需调用外部服务器托管的工具，应使用 MCP
    #
    # 3. 支持的客户端
    #    - Zed（原生支持）
    #    - VS Code（通过 vscode-acp 插件）
    #    - JetBrains IDEs
    #    - Neovim（通过兼容插件）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- ACP 服务端配置示例 ---")
    print("已创建独立 ACP 服务器文件：acp_server.py")
    print("\n--- VS Code 配置步骤 ---")
    print("1. 安装 vscode-acp 插件")
    print("2. 配置 ACP 服务器命令（指向 acp_server.py）")
    print("3. 在 Agent 面板中启动 DeepAgents 会话")

    print("\n[提示] 安装依赖：")
    print("  pip install deepagents-acp acp")
    print("  vscode安装插件： 搜索 ACP Client")

    print("\n[重要] ACP 服务器运行方式：")
    print("  方式1：直接运行独立文件")
    print("    python acp_server.py")
    print("\n  方式2：在 VS Code settings.json 中配置：")
    print('    "acp.command": "python",')
    print('    "acp.args": ["acp_server.py"]')

    print("\n[注意] ACP 使用 stdio 通信，服务器文件不能有任何  输出！")

if __name__ == "__main__":
    example_1()
