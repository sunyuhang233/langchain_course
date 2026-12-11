"""
Lesson 25 - 示例 5：综合实战 - 自定义 MCP 服务器与诱导功能
源文件: lesson25_deepagents_acp_mcp.py (example_5)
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

def example_5():
    """
    示例 5：综合实战 - 自定义 MCP 服务器与诱导功能

    目标：掌握如何创建自定义 MCP 服务器和使用诱导功能
    知识点：
      - 使用 FastMCP 创建自定义服务器
      - stdio 和 HTTP 传输服务器示例
      - 诱导功能（Elicitation）
      - 完整集成流程
    """
    print("\n===== 示例 5：综合实战 - 自定义 MCP 服务器 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 自定义 MCP 服务器与诱导功能
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. FastMCP 框架
    #    - 简化的 MCP 服务器开发框架
    #    - 支持 stdio 和 streamable-http 传输
    #    - 装饰器定义工具
    #
    # 2. 诱导功能（Elicitation）
    #    - MCP 服务器在工具执行期间请求用户输入
    #    - 服务器端：ctx.elicit(message=..., schema=...)
    #    - 客户端处理：on_elicitation 回调
    #    - 响应动作：accept（接受）、decline（拒绝）、cancel（取消）
    #
    # 3. 完整集成流程
    #    - 创建 MCP 服务器（FastMCP）
    #    - 启动服务器（stdio 或 HTTP）
    #    - 客户端连接并加载工具
    #    - 创建代理并调用
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- 自定义 MCP 服务器与诱导功能示例 ---")

    async def run_mcp_comprehensive_example():
        """异步运行 MCP 综合示例"""
        try:
            from langchain_mcp_adapters.client import MultiServerMCPClient, Callbacks
            from langchain_mcp_adapters.callbacks import MCPElicitResult as ElicitResult
            from langchain.agents import create_agent
            from typing import Any

            # ━━━ 回调 1：日志处理（接收服务器端 ctx.info/warning/error 等） ━━━
            async def on_logging_message(level: str, logger: str, data: Any):
                """处理服务器发送的日志消息"""
                print(f"\n[日志回调] 📜 [{level.upper()}] {logger}: {data}")

            # ━━━ 回调 2：进度处理（接收服务器端 ctx.report_progress） ━━━
            async def on_progress(progress: float, total: float | None, message: str, token: Any):
                """处理服务器发送的进度更新"""
                pct = f"{progress}/{total}" if total else f"{progress}"
                print(f"\n[进度回调] 📊 进度: {pct} | 消息: {message}")

            # ━━━ 回调 3：诱导处理（接收服务器端 ctx.elicit） ━━━
            async def on_elicitation(context, params, callback_context):
                """处理服务器的诱导请求"""
                msg = getattr(params, "message", str(params))
                print(f"\n[诱导回调] 📩 收到请求: {msg}")
                # context: 通常是 MCP 的底层会话对象（Session），用于维持连接状态。
                # params: 包含服务器发来的诱导请求详情（消息、Schema 等）。
                # callback_context: LangChain 适配器封装的上下文，可能包含请求 ID 或额外的元数据。
                print(f"[调试] context 类型: {type(context)} | 内容: {context}")
                print(f"[调试] params 类型: {type(params)} | 内容: {params}")
                print(f"[调试] callback_context 类型: {type(callback_context)} | 内容: {callback_context}")

                # 终端最简单的交互弹窗（实际生产可替换为 GUI/Web UI）
                while True:
                    choice = input("  请选择 [y]确认 / [n]拒绝 / [c]取消: ").strip().lower()
                    if choice in ("y", "n", "c"):
                        break
                    print("  ⚠️ 无效输入，请重新选择")

                if choice == "y":
                    return ElicitResult(action="accept", content={"confirm": True})
                elif choice == "n":
                    return ElicitResult(action="decline", content={"confirm": False})
                else:
                    return ElicitResult(action="cancel", content={})

            config = {"callbacks": [langfuse_handler]}
            # 连接 MCP 服务器（注册全部 3 个回调）
            client = MultiServerMCPClient(
                {
                    "comprehensive_server": {
                        "transport": "http",
                        "url": "http://localhost:8003/mcp",
                    }
                },
                callbacks=Callbacks(
                    on_logging_message=on_logging_message,
                    on_progress=on_progress,
                    on_elicitation=on_elicitation,
                ),
            )

            # 加载工具
            tools = await client.get_tools()
            print(f"成功加载 {len(tools)} 个工具")

            # 创建代理
            agent = create_agent(model=model, tools=tools)

            # 调用代理
            response = await agent.ainvoke(
                {"messages": [{"role": "user", "content": "请发送给张三一条通知"}]}, config=config
            )
            print(f"代理完整响应：{response}")
            print(f"\n✅ 代理响应: {response['messages'][-1].content}")
        except Exception as e:
            print(f"MCP 综合示例（需要实际服务器）：{e}")
            print("提示：请先启动 MCP 服务器再运行此示例")

    # 运行异步示例
    asyncio.run(run_mcp_comprehensive_example())

    print("\n" + "=" * 60)
    print("ACP 与 MCP 协议集成实战完成！")
    print("=" * 60)

if __name__ == "__main__":
    example_5()
