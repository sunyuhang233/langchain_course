"""
Lesson 27 - 示例 1：LangChain UI 概述与核心特性
源文件: lesson27_final_agent_chat_ui.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

def example_1():
    """
    示例 1：LangChain UI 概述与核心特性

    目标：了解 LangChain Agent Chat UI 是什么，能做什么
    知识点：
      - 核心定位：基于 Next.js 的开源对话界面
      - 核心能力：实时聊天、工具调用可视化、时间旅行调试、状态分叉
      - 兼容性：无缝对接 create_agent 创建的 Agent
      - 扩展性：支持生成式 UI，代码开源可自由定制
    """
    print("\n===== 示例 1：LangChain UI 概述与核心特性 =====")

    print("""
📖 LangChain Agent Chat UI 简介
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

核心定位：
  • 基于 Next.js 的开源对话界面
  • 专为 LangChain Agent 设计
  • 提供低代码的交互体验

核心能力：
  ✅ 实时聊天：与 Agent 进行自然语言对话
  ✅ 工具调用可视化：自动渲染工具调用过程和结果
  ✅ 时间旅行调试 (Time-Travel Debugging)：回溯和重放对话历史
  ✅ 状态分叉 (State Forking)：从任意对话节点创建新分支
  ✅ 中断线程可视化与交互

兼容性：
  • 无缝对接使用 create_agent 创建的 Agent
  • 支持本地运行或部署环境（如 LangSmith）
  • 自动解析并渲染工具调用及结果消息

扩展性：
  • 开箱即用渲染工具调用及结果消息
  • 支持生成式 UI（Generative UI）
  • 代码开源，可自由定制界面

官方仓库：https://github.com/langchain-ai/agent-chat-ui
托管版本：https://agentchat.vercel.app
官方文档：https://docs.langchain.com/oss/python/langchain/ui
    """)

    print("示例 1 演示完成！")
    print("=" * 60)

if __name__ == "__main__":
    example_1()
