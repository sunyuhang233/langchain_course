"""
Lesson 22 - 示例 1：Subagents 基础配置
源文件: lesson22_deepagents_subagents.py (example_1)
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

def example_1():
    """
    示例 1：Subagents 基础配置

    目标：理解 Subagents 的配置方法和核心概念
    知识点：
      - SubAgent 字典格式配置
      - 子代理的字段说明
      - 主代理如何调用子代理
    """
    print("\n===== 示例 1：Subagents 基础配置 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 核心概念：什么是 Subagents？
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Subagents 是 Deep Agents 中用于委托工作的子代理
    #
    # 工作原理：
    #   1. 主代理调用内置 task 工具，传入子任务描述
    #   2. Deep Agents 框架自动 spawn 一个临时子代理
    #   3. 子代理在隔离上下文中执行任务
    #   4. 子代理返回简洁的结果报告
    #   5. 主代理汇总多个子代理的结果
    #
    # 核心优势：
    #   ✅ 上下文隔离（Context Quarantine）
    #      子代理的详细工具调用不污染主上下文
    #      只返回最终结果，节省 token
    #
    #   ✅ 专业化分工
    #      不同子代理可配置不同指令、工具、模型
    #      适合多领域复杂任务
    #
    #   ✅ Token 优化
    #      避免长上下文导致的性能下降
    #      保持主代理上下文简洁
    #
    #   ✅ 并行执行（高级特性）
    #      多个子代理可同时运行
    #      适合独立子任务
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 配置子代理：字典格式（推荐）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 大多数场景使用字典格式，简单直观
    # 每个字段都有明确的作用
    model_sub = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)
    research_subagent = {
        "name": "research-agent",
        "description": "用于深入研究问题，执行互联网搜索并综合信息",
        "system_prompt": """你是一名优秀的研究员。你的职责：

1. 理解研究问题，分解为可搜索的查询
2. 使用 internet_search 工具查找相关信息
3. 综合搜索结果，形成全面的摘要
4. 引用信息来源

输出格式：
- 研究摘要（2-3 段）
- 关键发现（要点列表）
- 信息来源（带 URL）

保持回答简洁，不超过 500 字。""",
        "tools": [internet_search],
        "model": model_sub,  # 可选：覆盖主代理模型
    }
    # subagents 参数（list[dict | CompiledSubAgent] | None）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 配置子代理列表，每个子代理是一个字典或 CompiledSubAgent 对象
    #
    # 字典格式 SubAgent 字段：
    #   name (str, 必填)
    #     子代理的唯一标识符，主代理通过 task 工具调用时使用此名称
    #     元数据：AIMessage 和 streaming 中会包含 lc_agent_name 元数据
    #
    #   description (str, 必填)
    #     子代理的功能描述，主代理根据此描述决定何时委托任务
    #     要具体、可操作，避免模糊描述
    #
    #   system_prompt (str, 必填)
    #     子代理的指令，不继承自主代理
    #     应包含工具使用指导和输出格式要求
    #
    #   tools (list[Callable], 可选)
    #     子代理可使用的工具列表，不继承自主代理
    #     保持最小化，只包含必需工具
    #
    #   model (str | BaseChatModel, 可选)
    #     覆盖主代理的模型，省略则使用主代理的模型
    #     可传标识符字符串（如 "openai:gpt-5"）或 LangChain 模型对象
    #
    #   middleware (list[Middleware], 可选)
    #     额外的中间件，用于自定义行为、日志、速率限制等
    #     不继承自主代理
    #
    #   interrupt_on (dict[str, bool], 可选)
    #     配置特定工具的人工审核（HITL）
    #     子代理值会覆盖主代理设置，需要 checkpointer
    #
    #   skills (list[str], 可选)
    #     子代理的技能目录路径，不继承自主代理
    #     仅通用子代理自动继承主代理的 skills
    #
    # CompiledSubAgent 格式（复杂场景）：
    #   name (str, 必填)
    #   description (str, 必填)
    #   runnable (Runnable, 必填) - 预编译的 LangGraph 图
    ## 1. 先定义并编译一个 LangGraph 图
    # subgraph = StateGraph(...)
    # # ... 添加节点和边 ...
    # compiled_graph = subgraph.compile()

    # # 2. 将编译后的图传入 CompiledSubAgent
    # subagent = CompiledSubAgent(
    #     name="research-agent",
    #     description="用于深入研究问题",
    #     runnable=compiled_graph,  # 传入已编译的图
    # )
    # 多个子代理配置示例
    subagents = [research_subagent]

    model = init_chat_model("glm-5", model_provider="openai", temperature=0.3)

    agent = create_deep_agent(
        model=model,
        subagents=subagents,
        system_prompt="""你是一个研究协调员。
你可以通过 task 工具将专项研究委托给子代理。
子代理会返回简洁的报告，你负责汇总最终结果。

可用子代理：
- research-agent: 用于深入研究问题""",
    )

    config = {"callbacks": [langfuse_handler]}

    # 测试：委托研究任务
    print("\n--- 测试：委托子代理进行研究 ---")
    result = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    """请研究一下 LangChain 生态系统的发展现状。
这是一个复杂的研究任务，请委托给研究子代理完成。""",
                )
            ]
        },
        config=config,
    )

    print(f"\n研究结果:\n{result['messages'][-1].content}...")

if __name__ == "__main__":
    example_1()
