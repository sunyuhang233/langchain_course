"""
Lesson 26 - 示例 8：LangChain 集成演示
源文件: lesson26_langfuse_observability_testing.py (example_8)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os
import asyncio
load_dotenv()
model = init_chat_model("glm-5", model_provider="openai", temperature=0.3)

def example_8():
    """
    示例 8：LangChain 集成演示

    目标：掌握 Langfuse 与 LangChain 的集成方式
    知识点：
      - 手动追踪 (Manual Tracing)
      - 嵌套 Span 管理
      - 兼容 LangGraph 规范
    """
    print("\n===== 示例 8：LangChain 集成演示 =====")

    try:
        from langfuse import Langfuse

        client = Langfuse()

        # 方式 1：手动创建 Trace 和 Span（推荐，兼容所有框架）
        # 模拟一个 LangChain 链式调用
        with client.start_as_current_observation(
            name="langchain_chain_execution",
            as_type="chain",
            input={"query": "你好，请介绍一下你自己"},  # 使用字典传参，符合 LangGraph 规范
        ) as chain_span:
            print("✓ 主 Chain Trace 已创建")

            # 模拟 LLM 调用步骤
            with client.start_as_current_observation(
                name="llm_step",
                as_type="generation",
                input={"prompt": "你好，请介绍一下你自己"},
                output={"completion": "你好！我是一个 AI 助手，很高兴为你服务。"},
            ) as llm_span:
                print("  - LLM 调用 Span 已记录")

            # 模拟工具调用步骤
            with client.start_as_current_observation(
                name="tool_step",
                as_type="tool",
                input={"tool_name": "search", "query": "AI助手"},
                output={"result": "找到相关文档 3 篇"},
            ) as tool_span:
                print("  - 工具调用 Span 已记录")

            # 更新主 Span 的输出
            chain_span.update(output={"final_response": "根据搜索结果，我是一个 AI 助手..."})
            print("✓ Chain 执行完成，输出已更新")

        # 方式 2：使用 observe 装饰器（注意：仅适用于普通函数）
        print("\n--- 装饰器方式示例 (仅供参考) ---")

        # 推荐用法：仅用于普通函数，不用于 LangGraph 节点
        # LangGraph 节点必须返回 dict，否则报 INVALID_GRAPH_NODE_RETURN_VALUE
        from langfuse import observe

        @observe()
        def my_simple_function(query: str) -> dict:
            # 函数内部逻辑
            return {"answer": "AI 的回答"}

        # 调用
        result = my_simple_function("你好")

        print(f"✓ LangChain 集成配置完成{result}")
        print("✓ 所有调用将自动追踪到 LangFuse")

    except Exception as e:
        print(f"⚠ 示例 8 执行失败：{e}")

if __name__ == "__main__":
    example_8()
