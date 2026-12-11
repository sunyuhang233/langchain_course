"""
Lesson 22 - 示例 3：通用子代理
源文件: lesson22_deepagents_subagents.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from typing import Literal
from langchain.tools import tool
from deepagents import create_deep_agent, CompiledSubAgent
load_dotenv()
langfuse_handler = CallbackHandler()

@tool
def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
):
    """运行互联网搜索"""
    # 模拟搜索结果
    return f"搜索结果：关于 '{query}' 的前 {max_results} 条{topic}信息..."

@tool
def format_document(content: str) -> str:
    """格式化文档"""
    return f"格式化后的文档:\n{content}"

def example_3():
    """
    示例 3：通用子代理

    目标：理解通用子代理的作用和配置
    知识点：
      - 通用子代理的自动继承特性
      - 覆盖默认通用子代理
      - 上下文隔离 without 特殊行为
    """
    print("\n===== 示例 3：通用子代理 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 通用子代理（General-purpose Subagent）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Deep Agents 始终有一个可用的通用子代理
    #
    # 默认特性：
    #   - 与主代理相同的系统提示
    #   - 与主代理相同的工具集
    #   - 与主代理相同的模型（除非覆盖）
    #   - 自动继承主代理的 skills（如果配置）
    #
    # 使用场景：
    #   上下文隔离，但无需特殊行为
    #   复杂多步任务委托
    #   保持主上下文简洁
    #
    # 示例：
    #   主代理不直接执行
    #   而是委托给通用子代理：
    #   task(name="general-purpose", task="研究量子计算趋势")
    #   子代理内部执行所有搜索，只返回摘要
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    config = {"callbacks": [langfuse_handler]}
    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    # 方式 1：使用默认通用子代理（不配置 subagents 参数）
    agent_default = create_deep_agent(
        model=model,
        tools=[internet_search],
        system_prompt="""你是助手，可使用通用子代理处理复杂任务。""",
    )
    print("\n--- 测试：使用通用子代理处理复杂任务 ---")
    result = agent_default.invoke(
        {
            "messages": [
                (
                    "user",
                    """请研究一下 Python 异步编程的最佳实践。
    任务比较复杂，请委托给通用子代理完成。""",
                )
            ]
        },
        config=config,
    )

    # 方式 2：覆盖通用子代理配置
    # 例如：使用不同模型、不同工具集
    model_sub = init_chat_model("glm-4.7", model_provider="openai", temperature=0.3)
    custom_gp_subagent = {
        "name": "general-purpose",
        "description": "通用子代理，处理研究和多步任务",
        "system_prompt": """你是通用助手。
处理各种复杂任务，保持回答简洁。
使用可用工具完成任务。""",
        "tools": [format_document],
        "model": model_sub,  # 覆盖模型
    }

    agent_custom = create_deep_agent(
        model=model,
        tools=[internet_search],
        subagents=[custom_gp_subagent],  # 覆盖默认通用子代理
        system_prompt="""你是协调员，可委托任务给通用子代理。""",
    )

    # 测试：使用通用子代理
    print("\n--- 测试：使用覆盖的子代理处理复杂任务 ---")
    result = agent_custom.invoke(
        {
            "messages": [
                (
                    "user",
                    """请研究一下 Python 异步编程的最佳实践。
这个任务比较复杂，请委托给通用子代理完成。""",
                )
            ]
        },
        config=config,
    )

    print(f"\n研究结果:\n{result['messages'][-1].content[:400]}...")

if __name__ == "__main__":
    example_3()
