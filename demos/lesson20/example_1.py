"""
Lesson 20 - 示例 1：Deep Agents 框架定位
源文件: lesson20_deepagents_overview.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from deepagents import create_deep_agent
load_dotenv()
langfuse_handler = CallbackHandler()

def example_1():
    """
    示例 1：Deep Agents 框架定位

    目标：理解 Deep Agents 与 create_agent 的区别
    知识点：
      - Deep Agents 的设计理念
      - 与普通 Agent 的核心差异
      - 适用场景分析
    """
    print("\n===== 示例 1：Deep Agents 框架定位 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 核心概念：Deep Agents 到底是什么？
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Deep Agents 不是"更强大的模型"，而是：
    #
    # 1. 内置工具集：
    #    - 文件系统：ls, read_file, write_file, edit_file, glob, grep
    #    - 规划工具：write_todos（任务分解和跟踪）
    #    - 子代理：task（委托专项任务给临时子代理）
    #
    # 2. 自动上下文管理：
    #    - 自动将长内容写入文件，避免 token 超限
    #    - 自动总结对话历史
    #    - 智能压缩策略
    #
    # 3. 长任务支持：
    #    - 支持数小时甚至数天的持续任务
    #    - 内置检查点和恢复机制
    #    - 可与人类介入（HITL）结合
    #
    # 4. 沙箱执行：
    #    - 可选的沙箱后端，安全执行代码
    #    - 生产环境部署支持
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 对比表：create_agent vs create_deep_agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # | 特性              | create_agent    | create_deep_agent        |
    # |-------------------|-----------------|--------------------------|
    # | 文件系统          | 需自定义        | 内置（ls/read/write 等）  |
    # | 任务规划          | 需自定义        | 内置 write_todos         |
    # | 子代理            | 需手动实现      | 内置 task 工具           |
    # | 上下文管理        | 需手动实现      | 自动压缩和卸载           |
    # | 长任务支持        | 有限            | 原生支持（小时/天级）     |
    # | 沙箱执行          | 需自定义        | 内置 SandboxBackend      |
    # | 适用场景          | 简单对话/工具   | 复杂研究/数据分析/报告   |
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    from langchain.agents import create_agent
    from langchain.tools import tool

    # 模拟一个简单工具（对比用）
    @tool
    def simple_search(query: str) -> str:
        """简单搜索工具。"""
        return f"搜索结果：关于 '{query}' 的相关信息..."

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 方式 1：使用 create_agent（Lesson 5 学过）
    # 需要手动定义所有工具，包括文件操作
    basic_agent = create_agent(
        model=model,
        tools=[simple_search],
        system_prompt="你是一个助手。",
    )

    # 方式 2：使用 create_deep_agent（本课重点）
    # 自动内置文件系统、规划、子代理等工具
    deep_agent = create_deep_agent(
        model=model,
        # 可选：添加自定义工具（内置工具会自动加载）
        tools=[simple_search],
        system_prompt="""你是一个助手。""",
    )

    # 对比执行
    print("\n--- 使用 create_agent（普通 Agent）---")
    result1 = basic_agent.invoke(
        {"messages": [("user", "研究一下 LangChain 的发展历史")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"AI 回答: {result1['messages'][-1].content}...")

    print("\n--- 使用 create_deep_agent（深度 Agent1）---")
    result2 = deep_agent.invoke(
        {"messages": [("user", "研究一下 LangChain 的发展历史")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"AI 回答: {result2['messages'][-1].content}...")

    print("\n--- 使用 create_deep_agent（深度 Agent 多子代理）---")
    result3 = deep_agent.invoke(
        {"messages": [("user", "研究一下 LangChain 的发展历史，请委托2个不同的子代理完成")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI 回答: {result3['messages'][-1].content}...")

if __name__ == "__main__":
    example_1()
