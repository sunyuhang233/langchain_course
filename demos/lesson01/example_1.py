"""
Lesson 01 - 示例 1：最简单的 Agent - Hello World
源文件: lesson01_environment_and_quickstart.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_1():
    """
    示例 1：最简单的 Agent - Hello World

    目标：创建一个能回答简单问题的 Agent
    知识点：
      - 初始化大模型
      - 创建基础 Agent
      - 调用 Agent 并获取结果
    """
    print("\n===== 示例 1：最简单的 Agent =====")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai")
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # init_chat_model：初始化聊天模型
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 返回 BaseChatModel 实例。
    #
    # 参数：
    #   - 第一个参数：模型名称
    #   - model_provider：API 提供商
    #     "openai" 表示使用 OpenAI 兼容的 API 格式
    #     豆包、通义千问等都支持这个格式
    #   - temperature：控制输出随机性
    #     0=完全确定  1=最大创意
    #   - max_tokens：最大输出长度
    #   - timeout：API 超时（秒）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    agent = create_agent(
        model=model,
        system_prompt="你是一个友好的助手，用简洁的方式回答问题。",
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # create_agent：创建 Agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangChain 对 LangGraph 的高层封装，内部调用
    # create_react_agent。自动处理以下逻辑：
    #
    #   1. 工具绑定：model.bind_tools(tools)
    #   2. System Prompt 注入：在消息前插入
    #      SystemMessage
    #   3. ReAct 循环：Reason → Act → Observe
    #   4. 消息状态管理：自动维护对话历史
    #   5. 结构化输出：response_format 参数
    #   6. 中间件和回调：集成 LangGraph 执行
    #
    # system_prompt 参数：
    #   定义 Agent 的行为和角色
    #   内部会在消息列表最前面插入 SystemMessage
    #
    # 等价代码对比：
    #   # create_agent（1行）
    #   agent = create_agent(model, tools=[search],
    #       system_prompt="你是助手")
    #
    #   # 手动实现（约15行）
    #   from langgraph.prebuilt import create_react_agent
    #   graph = create_react_agent(
    #       model.bind_tools([search]))
    #   # 还需手动拼接 system_prompt ...
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    result = agent.invoke(
        {"messages": [("user", "你好，请介绍一下 LangChain")]},
        config={"callbacks": [langfuse_handler]},
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # agent.invoke()：调用 Agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # 输入格式: {"messages": [...]}
    #   一个字典，包含消息列表
    #   消息写法:
    #     [("user", "你好")]      ← 简写元组
    #     [HumanMessage("你好")]  ← 消息类
    #   常见角色:
    #     "user"/"human"   → 用户消息
    #     "system"         → 系统消息
    #     "assistant"/"ai" → AI 回复
    #     "tool"           → 工具返回
    #
    # 输出格式: {"messages": [...]}
    #   同样是一个字典，包含完整对话历史
    #   包括工具调用记录
    #
    # 获取 AI 回复:
    #   result["messages"][-1].content
    #     [-1]     → 最后一条（最新回复）
    #     .content → 消息文本
    #
    # 为什么是 {"messages":[...]} 而不是字符串？
    #   LangGraph Agent 内部维护状态图（State Graph），
    #   "messages" 是状态核心字段。
    #   这种设计天然支持多轮对话、工具调用等。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # config={"callbacks": [...]}
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # config 全名: RunnableConfig
    # LangChain/LangGraph 的统一运行时配置。
    # 控制 Agent 的执行环境，而非输入数据。
    #
    # 常用配置项:
    #
    #   1. callbacks - 回调处理器列表
    #      → 追踪执行（工具调用、模型调用、耗时）
    #      → 不传也可以，Agent 仍正常工作
    #
    #   2. configurable - 运行时参数
    #      {"configurable": {"thread_id": "session_001"}}
    #      → thread_id: 会话标识符
    #      → 使用 checkpointer 时决定哪个会话
    #
    #   3. recursion_limit - 递归深度
    #      → 最多执行多少步（防无限循环）
    #      → 默认 25
    #
    # 完整示例:
    #   agent.invoke(
    #       {"messages": [("user", "你好")]},
    #       config={
    #           "callbacks": [langfuse_handler],
    #           "configurable": {"thread_id": "u123"},
    #           "recursion_limit": 25,
    #       },
    #   )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print(f"AI 回复: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
