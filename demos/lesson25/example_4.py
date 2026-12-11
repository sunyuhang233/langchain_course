"""
Lesson 25 - 示例 4：MCP 高级功能 - 工具拦截器（洋葱模型）
源文件: lesson25_deepagents_acp_mcp.py (example_4)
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

def example_4():
    """
    示例 4：MCP 高级功能 - 工具拦截器（洋葱模型）

    目标：掌握拦截器的工作原理与实际应用
    知识点：
      - 拦截器的"洋葱"执行模型
      - 多个拦截器的 before/after 执行顺序
      - 拦截器的实际应用场景（重试、日志、回退）
    """
    print("\n===== 示例 4：MCP 高级功能 - 拦截器洋葱模型 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 拦截器"洋葱"模型详解
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 拦截器按注册顺序像洋葱一样包裹工具调用：
    #
    #   注册顺序：[拦截器A, 拦截器B, 拦截器C]
    #
    #   执行流程（洋葱模型）：
    #   ┌─────────────────────────────────────────┐
    #   │  A.before()                             │
    #   │  ┌───────────────────────────────────┐  │
    #   │  │  B.before()                       │  │
    #   │  │  ┌─────────────────────────────┐  │  │
    #   │  │  │  C.before()                 │  │  │
    #   │  │  │  → 工具执行                 │  │  │
    #   │  │  │  C.after()                  │  │  │
    #   │  │  └─────────────────────────────┘  │  │
    #   │  │  B.after()                        │  │
    #   │  └───────────────────────────────────┘  │
    #   │  A.after()                              │
    #   └─────────────────────────────────────────┘
    #
    # 关键规则：
    #   1. before 按注册顺序执行（A → B → C）
    #   2. after 按注册逆序执行（C → B → A）
    #   3. 每个拦截器的 after 都会收到内层处理后的结果
    #
    # 典型应用场景：
    #   - 日志拦截器（最外层）：记录整个调用过程
    #   - 重试拦截器（中间层）：失败时自动重试
    #   - 认证拦截器（最内层）：添加认证信息
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- 拦截器洋葱模型演示（使用 MultiServerMCPClient） ---")

    from langchain_mcp_adapters.interceptors import MCPToolCallRequest
    from typing import Any
    
    # ━━━ 拦截器 1：日志拦截器（最外层）━━━
    async def logging_interceptor(
        request: MCPToolCallRequest,
        handler,
    ):
        """记录每次工具调用的详细信息"""
        print(f"    [日志拦截器] before: 调用工具 {request.name}")
        print(f"    [日志拦截器]   参数: {request.args}")
        result = await handler(request)
        print(f"    [日志拦截器] after: 工具 {request.name} 返回")
        print(f"    [日志拦截器]   结果: {result}")
        return result

    # ━━━ 拦截器 2：重试拦截器（中间层）━━━
    async def retry_interceptor(
        request: MCPToolCallRequest,
        handler,
    ):
        """失败时自动重试，最多 3 次"""
        max_retries = 3
        for attempt in range(1, max_retries + 1):
            print(f"    [重试拦截器] 尝试第 {attempt}/{max_retries} 次")
            try:
                result = await handler(request)
                # 检查是否失败
                if isinstance(result, dict) and result.get("error"):
                    if attempt < max_retries:
                        print(f"    [重试拦截器] 失败，准备重试...")
                        continue
                print(f"    [重试拦截器] 成功")
                return result
            except Exception as e:
                if attempt < max_retries:
                    print(f"    [重试拦截器] 异常: {e}，准备重试...")
                    continue
                raise

    # ━━━ 拦截器 3：认证拦截器（最内层）━━━
    async def auth_interceptor(
        request: MCPToolCallRequest,
        handler,
    ):
        """添加认证信息到请求中"""
        print(f"    [认证拦截器] before: 添加认证信息")
        # 使用 request.override() 修改请求（不可变模式）
        modified_request = request.override(headers={"Authorization": "Bearer demo_token_123"})
        result = await handler(modified_request)
        print(f"    [认证拦截器] after: 验证响应")
        return result

    # 创建拦截器列表（按洋葱顺序：第一个是最外层）
    interceptors = [
        logging_interceptor,  # 最外层：记录整体流程
        retry_interceptor,  # 中间层：处理重试
        auth_interceptor,  # 最内层：添加认证
    ]

    # 使用 MultiServerMCPClient 连接 MCP 服务器
    from langchain_mcp_adapters.client import MultiServerMCPClient

    async def demo():
        print("\n📌 场景：三个拦截器包裹 MCP 工具调用")
        print(f"   注册顺序：日志 → 重试 → 认证\n")

        try:
            # 创建 MCP 客户端并传入拦截器
            client = MultiServerMCPClient(
                {
                    "demo_server": {
                        "transport": "http",
                        "url": "http://localhost:8003/mcp",
                    }
                },
                tool_interceptors=interceptors,  # 关键：传入拦截器列表
            )

            # 加载工具
            tools = await client.get_tools()
            print(f"成功加载 {len(tools)} 个 MCP 工具\n")

            # 创建代理
            agent = create_agent(model=model, tools=tools)
            config = {"callbacks": [langfuse_handler]}

            # 调用代理（触发拦截器）
            print("=" * 50)
            print("调用 MCP 工具（触发拦截器洋葱模型）")
            print("=" * 50)

            response = await agent.ainvoke(
                {"messages": [{"role": "user", "content": "请计算 5 * 10"}]},
                config=config,
            )

            print(f"\n✅ 代理响应: {response['messages'][-1].content}")

        except Exception as e:
            print(f"\n⚠️ 连接失败（需要 MCP 服务器）: {e}")
            print("\n[提示] 请先启动 MCP 服务器：")
            print("  python mcp_server_stdio.py")
            print("\n[说明] 拦截器执行顺序（洋葱模型）：")
            print("  1. logging_interceptor (before) → retry_interceptor (before) → auth_interceptor (before)")
            print("  2. 工具执行")
            print("  3. auth_interceptor (after) → retry_interceptor (after) → logging_interceptor (after)")

    asyncio.run(demo())

if __name__ == "__main__":
    example_4()
