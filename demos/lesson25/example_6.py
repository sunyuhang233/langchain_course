"""
Lesson 25 - 示例 6：实战 - 连接 bing-cn-mcp-server（必应中文搜索）
源文件: lesson25_deepagents_acp_mcp.py (example_6)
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

def example_6():
    """
    示例 6：实战 - 连接 bing-cn-mcp-server（必应中文搜索）

    目标：掌握如何连接真实的第三方 MCP 服务器
    知识点：
      - stdio 模式连接本地 MCP 服务器
      - HTTP 模式连接远程 MCP 服务器
      - 使用必应搜索工具进行网络搜索
      - 实际项目中的 MCP 集成
    """
    print("\n===== 示例 6：连接 bing-cn-mcp-server（必应中文搜索） =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # bing-cn-mcp-server 简介
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # bing-cn-mcp-server 是一个基于 MCP 协议的必应中文搜索服务器
    #
    # 功能特性：
    #   - 🔍 实时搜索：使用必应中文搜索引擎获取最新网络信息
    #   - 📄 网页抓取：自动抓取并提取搜索结果中的网页内容
    #   - 🌐 中文优化：专为中文搜索优化，支持简体中文结果
    #   - 🔒 无需密钥：不需要申请 API 密钥，开箱即用
    #   - 🚫 智能过滤：自动过滤无法抓取的网站（知乎、微信公众号等）
    #
    # 提供的工具：
    #   1. bing_search - 必应搜索
    #      参数：query（必填）、count（可选，默认10）、offset（可选，默认0）
    #   2. crawl_webpage - 网页抓取
    #      参数：uuids（必填）、urlMap（必填，UUID到URL的映射）
    #
    # 安装要求：
    #   - Node.js 18+ （推荐 20+）
    #   - npx 命令可用
    #
    # 本地编译（可选，优先使用本地源码）：
    #   cd bing-cn-mcp-server
    #   npm install
    #   npm run build
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- bing-cn-mcp-server 连接示例 ---")
    print("[提示] 运行前请确保已安装 Node.js 18+")

    async def run_bing_mcp_example():
        """异步运行 bing-cn-mcp 示例"""
        import os
        import subprocess
        import platform

        try:
            from langchain_mcp_adapters.client import MultiServerMCPClient
            from langchain.agents import create_agent

            config = {"callbacks": [langfuse_handler]}

            # ═══════════════════════════════════════════════
            # 方式 1：stdio 模式（本地子进程）
            # ═══════════════════════════════════════════════
            # 适用场景：本地开发、单用户使用
            # 优势：无需部署服务器，直接通过 npx 或本地源码启动
            # 注意：Windows 系统 command 应为 "cmd"，args 添加 "/c"
            print("\n[方式 1] stdio 模式 - 本地连接")
            print("-" * 50)

            is_windows = platform.system() == "Windows"

            if is_windows:
                bing_stdio_config = {
                    "bing-search": {
                        "transport": "stdio",
                        "command": "cmd",
                        "args": ["/c", "npx", "-y", "bing-cn-mcp"],
                    }
                }
            else:
                bing_stdio_config = {
                    "bing-search": {
                        "transport": "stdio",
                        "command": "npx",
                        "args": ["-y", "bing-cn-mcp"],
                    }
                }

            try:
                # 创建 MCP 客户端（stdio 模式）
                client_stdio = MultiServerMCPClient(bing_stdio_config)

                # 加载工具
                tools_stdio = await client_stdio.get_tools()
                print(f"✅ stdio 模式成功加载 {len(tools_stdio)} 个工具")

                # 显示工具名称
                for tool in tools_stdio:
                    print(f"  - {tool.name}: {tool.description}")

                # 创建代理
                agent_stdio = create_agent(model=model, tools=tools_stdio)

                # 调用代理 - 搜索示例
                print("\n[演示] 使用必应搜索：")
                response = await agent_stdio.ainvoke(
                    {
                        "messages": [
                            {"role": "user", "content": "请使用 bing_search 搜索'人工智能最新进展'，返回前5条结果"}
                        ]
                    },
                    config=config,
                )
                print(f"✅ 搜索结果：{response['messages'][-1].content}")
            except Exception as e:
                error_str = str(e)
                print(f"\n⚠️ HTTP 模式连接失败：{e}")
                if "400" in error_str or "Bad Request" in error_str:
                    print("\n[诊断] 400 错误通常由以下原因引起：")
                    print("1. MCP SDK 版本不兼容（客户端 vs 服务端）")
                    print("2. 服务器未正确编译：cd bing-cn-mcp-server && npm run build")
                    print("3. 请求格式被中间件修改（已改用原生 http 模块修复）")
                    print("\n[替代方案] 推荐使用 stdio 模式或 mcp-proxy：")
                    print("  # 方式 1：直接使用 stdio（推荐）")
                    print("  python lesson25_deepagents_acp_mcp.py 6  # 已自动演示 stdio")
                    print("  # 方式 2：使用官方 mcp-proxy 桥接")
                    print("  npx @anthropic-ai/mcp-proxy --port 8004 -- npx -y bing-cn-mcp")

        except Exception as e:
            print(f"bing-cn-mcp 示例运行失败：{e}")
            print("提示：请确保已安装 langchain-mcp-adapters：pip install langchain-mcp-adapters")

    # 运行异步示例
    asyncio.run(run_bing_mcp_example())

if __name__ == "__main__":
    example_6()
