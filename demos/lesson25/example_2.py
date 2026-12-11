"""
Lesson 25 - 示例 2：MCP 协议 - 连接多个 MCP 服务器
源文件: lesson25_deepagents_acp_mcp.py (example_2)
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

def example_2():
    """
    示例 2：MCP 协议 - 连接多个 MCP 服务器

    目标：掌握 MCP 的核心概念与 MultiServerMCPClient 使用
    知识点：
      - MCP 协议简介（Model Context Protocol）
      - MultiServerMCPClient 连接多服务器
      - stdio 和 HTTP 传输方式
      - 工具加载与代理创建
      - MCP vs Tools vs Skills 对比分析
    """
    print("\n===== 示例 2：MCP 协议 - 多服务器连接 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # MCP vs Tools vs Skills 核心对比
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangChain 提供了三种工具/能力抽象方式，各有适用场景：
    #
    # 1. LangChain Tools（内置工具）
    #    - 定义方式：@tool 装饰器或继承 BaseTool
    #    - 运行位置：与代理同一进程
    #    - 适用场景：简单、独立的本地功能
    #    - 优势：简单直接、无需额外配置
    #    - 劣势：无法跨进程、无法远程调用
    #    - 示例：
    #      @tool
    #      def calculate(expression: str) -> str:
    #          return str(eval(expression))
    #
    # 2. LangChain Skills（技能组合）
    #    - 定义方式：将多个工具/代理组合为可复用的技能
    #    - 运行位置：与代理同一进程
    #    - 适用场景：需要组合多个步骤的复杂任务
    #    - 优势：可复用、可组合、支持复杂逻辑
    #    - 劣势：仍需本地部署、无法跨进程
    #    - 示例：
    #      skill = create_skill([search_tool, analyze_tool, report_tool])
    #
    # 3. MCP（Model Context Protocol）
    #    - 定义方式：独立的 MCP 服务器（FastMCP）
    #    - 运行位置：独立进程或远程服务器
    #    - 适用场景：跨进程、远程调用、多代理共享
    #    - 优势：标准化协议、支持远程、多代理共享、解耦
    #    - 劣势：需要额外部署、配置复杂
    #    - 示例：
    #      client = MultiServerMCPClient({"server": {"transport": "http", "url": "..."}})
    #      tools = await client.get_tools()
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 选择建议：
    #   - 简单本地工具 → 使用 @tool
    #   - 复杂可复用逻辑 → 使用 Skills
    #   - 跨进程/远程/共享 → 使用 MCP
    #   - 需要标准化协议 → 使用 MCP
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- MCP vs Tools vs Skills 对比 ---")
    print("1. LangChain Tools（内置工具）")
    print("   - 本地运行，简单直接")
    print("   - 适合独立功能")

    print("\n2. LangChain Skills（技能组合）")
    print("   - 组合多个工具为可复用技能")
    print("   - 适合复杂流程")

    print("\n3. MCP（Model Context Protocol）")
    print("   - 独立服务器，支持远程调用")
    print("   - 标准化协议，多代理共享")
    print("   - 支持工具、资源、提示词")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # MCP 协议核心概念
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # MCP（Model Context Protocol）是开放协议，用于：
    #
    # 1. 标准化上下文提供
    #    - 应用程序向 LLM 提供工具和上下文的标准方式
    #    - 解耦工具提供者和消费者
    #
    # 2. 传输方式
    #    - stdio：本地子进程通信（适合本地工具）
    #    - HTTP（Streamable HTTP）：远程服务器通信
    #
    # 3. 核心能力
    #    - 工具（Tools）：可调用的功能
    #    - 资源（Resources）：文件、数据库记录等
    #    - 提示词（Prompts）：预定义的提示模板
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 创建 MCP 客户端连接示例服务器
    print("\n--- 创建 MCP 客户端 ---")
    print("\n[提示] 安装依赖：")
    print("  pip install langchain-mcp-adapters")
    print("  # 或")
    print("  uv add langchain-mcp-adapters")

    async def run_mcp_example():
        """异步运行 MCP 示例"""
        try:
            from langchain_mcp_adapters.client import MultiServerMCPClient
            from langchain.agents import create_agent

            dir = os.path.join(os.getcwd(), "mcp_server_stdio.py")

            # 检查服务器文件是否存在
            if not os.path.exists(dir):
                print(f"错误：找不到 MCP 服务器文件 {dir}")
                return

            # 连接 MCP 服务器（此处使用示例配置）
            # 实际使用时替换为真实的服务器地址
            try:
                client = MultiServerMCPClient(
                    {
                        "example_server": {
                            "transport": "stdio",#http
                            "command": "python",
                            "args": [dir],  # 替换为实际路径
                        },
                    }
                )
                tools = await client.get_tools()
                print(f"成功加载 {len(tools)} 个 MCP 工具")
            except Exception as e:
                error_msg = str(e)
                print(f"连接 MCP 服务器失败：{e}")
                if "TaskGroup" in error_msg or "sub-exception" in error_msg:
                    print("\n[诊断] 'TaskGroup' 错误通常意味着 MCP 服务端进程启动失败。")
                    print("请检查：")
                    print("1. 是否已安装 fastmcp 和 pydantic: pip install fastmcp pydantic")
                    print(f"2. 尝试手动运行服务器查看具体报错: python {dir}")
                return

            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # client = MultiServerMCPClient(
            #     {
            #         "example_server_http": {
            #             "transport": "http",
            #             "url": "http://localhost:8003/mcp",
            #         }
            #     }
            # )
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # MultiServerMCPClient 参数详解
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # MultiServerMCPClient 构造函数接受以下参数：
            #
            # 1. connections (dict, 必填)
            #    定义要连接的所有 MCP 服务器。
            #    - 键：服务器名称（自定义字符串，用于后续引用）
            #    - 值：服务器配置字典（根据 transport 不同参数不同）
            #
            #    A. stdio 传输模式（本地子进程）：
            #       {
            #           "server_name": {
            #               "transport": "stdio",           # 固定值
            #               "command": "python",            # 启动命令
            #               "args": ["/path/to/server.py"], # 命令参数列表
            #               "env": {"KEY": "VALUE"}         # (可选) 环境变量
            #           }
            #       }
            #
            #    B. http 传输模式（远程服务器）：
            #       {
            #           "server_name": {
            #               "transport": "http",            # 固定值
            #               "url": "http://localhost:8084/mcp", # 服务器 URL
            #               "headers": {                    # (可选) 自定义请求头
            #                   "Authorization": "Bearer TOKEN"
            #               }
            #           }
            #       }
            #
            # 2. callbacks (Optional[Callbacks])
            #    用于监听 MCP 服务器事件的回调函数集合。
            #    from langchain_mcp_adapters.client import Callbacks
            #    callbacks = Callbacks(
            #        on_progress=lambda p, t: print(f"进度: {p}/{t}"),       # 监听长时间运行工具的进度
            #        on_logging_message=lambda msg: print(f"日志: {msg}"),   # 监听服务器日志
            #        on_elicitation=handler_func                             # 处理服务器的诱导请求
            #    )
            #
            # 3. tool_interceptors (Optional[List[Callable]])
            #    用于在工具执行前后修改请求或响应的拦截器函数列表。
            #    - 拦截器是异步函数，接收 (request, handler) 两个参数
            #    - 支持修改工具参数、实现重试逻辑、添加认证头等
            #    from langchain_mcp_adapters.interceptors import MCPToolCallRequest
            #    async def my_interceptor(request: MCPToolCallRequest, handler):
            #        modified_request = request.override(args={"new_param": "value"})
            #        return await handler(modified_request)
            #    tool_interceptors = [my_interceptor]
            #

            # 获取工具
            tools = await client.get_tools()
            print(f"成功加载 {len(tools)} 个 MCP 工具")

            # 创建代理
            agent = create_agent(model=model, tools=tools)
            config = {"callbacks": [langfuse_handler]}
            # 调用代理
            response = await agent.ainvoke({"messages": [{"role": "user", "content": "请计算 15 + 27"}]}, config=config)
            print(f"代理响应：{response["messages"][-1].content}")

        except Exception as e:
            print(f"MCP 连接示例（需要实际服务器）：{e}")
            print("提示：请先启动 MCP 服务器再运行此示例")

    # 运行异步示例
    asyncio.run(run_mcp_example())

if __name__ == "__main__":
    example_2()
