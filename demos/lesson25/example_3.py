"""
Lesson 25 - 示例 3：MCP 核心功能 - 工具、资源与提示词
源文件: lesson25_deepagents_acp_mcp.py (example_3)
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

def example_3():
    """
    示例 3：MCP 核心功能 - 工具、资源与提示词

    目标：掌握 MCP 的工具、资源和提示词加载方法
    知识点：
      - 工具加载与结构化内容
      - 资源加载（Blob 对象）
      - 提示词加载与参数化
      - 多模态内容支持
    """
    print("\n===== 示例 3：MCP 核心功能 - 工具、资源与提示词 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # MCP 核心功能详解
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 工具（Tools）
    #    - 加载：tools = await client.get_tools()
    #    - 结构化内容：message.artifact["structured_content"]
    #    - 多模态内容：message.content_blocks（text, image）
    #
    # 2. 资源（Resources）
    #    - 加载：blobs = await client.get_resources("server_name")
    #    - 按 URI 加载：blobs = await client.get_resources("server_name", uris=[...])
    #    - 转换为 LangChain 的 Blob 对象
    #
    # 3. 提示词（Prompts）
    #    - 加载：messages = await client.get_prompt("server_name", "prompt_name")
    #    - 带参数：messages = await client.get_prompt("server_name", "prompt_name", arguments={...})
    #    - 转换为 LangChain 消息格式
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- MCP 工具、资源、提示词加载示例 ---")

    async def run_mcp_features_example():
        """异步运行 MCP 功能示例"""
        try:
            from langchain_mcp_adapters.client import MultiServerMCPClient
            from langchain.agents import create_agent

            dir = os.path.join(os.getcwd(), "mcp_server_stdio.py")
            config = {"callbacks": [langfuse_handler]}
            # 连接 MCP 服务器
            client = MultiServerMCPClient(
                {
                    "feature_server": {
                        "transport": "stdio",
                        "command": "python",
                        "args": [dir],  # 注意：必须是列表格式
                    }
                }
            )

            # 1. 加载工具
            print("\n[1] 加载工具")
            tools = await client.get_tools()
            print(f"成功加载 {len(tools)} 个工具")

            # 2. 加载资源
            print("\n[2] 加载资源")
            try:
                blobs = await client.get_resources("feature_server")
                print(f"成功加载 {len(blobs)} 个资源")
                for blob in blobs[:3]:  # 只显示前3个
                    print(f"  - 资源路径：{blob}")
            except Exception as e:
                print(f"资源加载示例（需要实际服务器）：{e}")

            # 3. 加载提示词（带参数）
            print("\n[3] 加载提示词")
            try:
                # 注意：summarize 提示词要求必须提供 text 参数
                messages = await client.get_prompt(
                    "feature_server",
                    "summarize",
                    arguments={"text": "Python 是一门非常流行的编程语言，以其简洁和可读性著称。"},
                )
                print(f"成功加载提示词，包含 {len(messages)} 条消息")
                print(f"提示词内容预览：{messages[0].content}")
            except Exception as e:
                print(f"提示词加载示例（需要实际服务器）：{e}")

            # 4. 创建代理并使用工具
            print("\n[4] 创建代理并调用")
            agent = create_agent(model=model, tools=tools)
            # 明确要求调用结构化天气工具
            response = await agent.ainvoke(
                {"messages": [{"role": "user", "content": "请调用 get_weather_structured 查询北京的结构化天气数据"}]},
                config=config,
            )
            print(f"代理响应：{response}")

            # 演示：如何访问结构化内容
            print("\n[演示] 访问结构化内容 (Structured Content)")
            for msg in response.get("messages", []):
                # MCP 工具返回的结构化内容通常存储在 artifact 属性中
                if hasattr(msg, "artifact") and msg.artifact:
                    structured_content = msg.artifact.get("structured_content")
                    if structured_content:
                        print(f"  ✅ 发现结构化内容：{structured_content}")
                    else:
                        print("  ℹ️ 消息包含 artifact 但未找到 structured_content")

        except Exception as e:
            print(f"MCP 功能示例（需要实际服务器）：{e}")
            print("提示：请先启动 MCP 服务器再运行此示例")

    # 运行异步示例
    asyncio.run(run_mcp_features_example())

    print("\n[提示] MCP 工具支持返回结构化内容和多模态内容：")
    print("  - 结构化内容：message.artifact['structured_content']")
    print("  - 多模态内容：message.content_blocks（text, image）")
    print("  - 资源加载：转换为 LangChain 的 Blob 对象")
    print("  - 提示词加载：转换为 LangChain 消息格式")

if __name__ == "__main__":
    example_3()
