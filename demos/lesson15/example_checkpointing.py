"""
Lesson 15 - 补充示例：子代理 Checkpointing 模式说明
源文件: lesson15_multi_agent_basics.py (example_checkpointing)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
import asyncio
import json
load_dotenv()
langfuse_handler = CallbackHandler()

def example_checkpointing():
    """
    补充示例：子代理 Checkpointing 模式说明

    目标：理解子代理的持久化模式选择
    知识点：
      - 继承 Checkpointer 模式（默认）
      - 持续对话模式（checkpointer=True）
      - 状态可见性
    """
    print("\n===== 补充示例：子代理 Checkpointing 模式 =====")

    from langchain.agents import create_agent
    from langchain.tools import tool
    from langgraph.checkpoint.memory import InMemorySaver

    @tool
    def simple_tool(query: str) -> str:
        """简单工具。"""
        return f"处理结果：{query}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 模式 1：继承 Checkpointer（默认）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 每个子代理调用从空白状态开始
    # 支持 interrupts，安全并行执行
    subagent_fresh = create_agent(
        model=model,
        tools=[simple_tool],
        system_prompt="你是子代理，每次调用都是全新的对话。",
        # 不设置 checkpointer，继承主代理的 checkpointer（如果有）
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 模式 2：持续对话模式
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 子代理维护自己的对话历史
    # 跨调用持久化，适合需要记忆的专用代理
    subagent_persistent = create_agent(
        model=model,
        tools=[simple_tool],
        system_prompt="你是子代理，能记住之前的对话。",
        checkpointer=InMemorySaver(),  # 子代理有自己的持久化
    )

    print("\n--- Checkpointer 模式对比 ---")
    print(
        """
    ┌─────────────────────┬──────────────────────────┬──────────────────────┐
    │       特性          │    继承模式（默认）       │   持续对话模式       │
    ├─────────────────────┼──────────────────────────┼──────────────────────┤
    │ 状态初始化          │ 每次调用空白状态          │ 从存储恢复状态        │
    │ 对话记忆            │ 无（子代理内部无记忆）     │ 有（跨调用记忆）      │
    │ 并行执行            │ 安全                       │ 需要小心处理         │
    │ Interrupts 支持     │ 支持                       │ 支持                 │
    │ 适用场景            │ 大多数子代理场景          │ 需要专用记忆的代理    │
    └─────────────────────┴──────────────────────────┴──────────────────────┘

    选择建议：
    - 默认使用继承模式（不设置 checkpointer）
    - 仅当子代理需要记住跨调用历史时使用持续对话模式
    - 注意：持续对话模式需要管理独立的 thread_id

    状态可见性说明：
    - 子代理在工具函数中调用，LangGraph 无法静态发现它们
    - get_state(subgraphs=True) 不会返回子代理状态
    - 如需读取嵌套状态，使用节点函数调用子代理（见第 19 课）
    """
    )

if __name__ == "__main__":
    example_checkpointing()
