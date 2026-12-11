"""
Lesson 08 - 示例 2：动态运行时上下文（State）
源文件: lesson08_context_engineering.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from langgraph.store.memory import InMemoryStore
from langgraph.store.sqlite import SqliteStore
from langgraph.types import Command
from langchain_core.messages import ToolMessage
from dataclasses import dataclass
from typing import Any, NotRequired
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_2():
    """
    示例 2：动态运行时上下文（State）

    目标：掌握 State 的使用
    知识点：
      - 读取 State
      - 更新 State
      - State 的生命周期
    """
    print("\n===== 示例 2：动态运行时上下文（State）=====")

    from langchain.agents.middleware import AgentState, after_model
    from langgraph.runtime import Runtime
    from langgraph.types import Command
    from typing import Any, NotRequired

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：Command from langgraph.types
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Command 是 LangGraph 用于从工具内部向图发送
    # 指令的返回类型。常见用途：
    #
    #   Command(update={"key": value})
    #     → 更新 State 中指定字段
    #   Command(goto="node_name")
    #     → 跳转到指定节点
    #
    # 工具返回 Command 后，LangGraph 会：
    #   1. 执行 update 中指定的状态更新
    #   2. 继续图的执行流程
    #
    # 这是工具修改 AgentState 的标准方式——
    # 工具不能直接修改 state，必须通过 Command
    # 声明更新意图，由 LangGraph 框架执行。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    class AppState(AgentState):
        """自定义应用状态。"""

        conversation_topic: NotRequired[str]
        user_preferences: NotRequired[dict]

    # 工具：访问 State
    @tool
    def get_state_info(runtime: ToolRuntime) -> str:
        """获取当前对话状态信息。"""
        state = runtime.state
        topic = state.get("conversation_topic", "未设置")
        return f"当前话题: {topic}"

    # 工具：更新 State
    @tool
    def set_topic(new_topic: str, runtime: ToolRuntime) -> Command:
        """
        设置对话话题。

        参数:
            new_topic: 新的话题

        返回:
            状态更新命令
        """
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # Command 返回规范（create_agent 场景）
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 当工具需要同时更新状态和响应 LLM 时：
        #   - "conversation_topic": 更新自定义状态字段
        #   - "messages": 添加工具响应消息到对话历史
        # 这样 LangGraph 能正确处理两个更新。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        tool_call_id = runtime.tool_call_id
        return Command(
            update={
                "conversation_topic": new_topic,
                "messages": [
                    ToolMessage(
                        content=f"✅ 话题已设置为: {new_topic}",
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

    # 中间件：追踪状态变化
    @after_model(state_schema=AppState)
    def track_state(state: AppState, runtime: Runtime) -> dict[str, Any] | None:
        """记录状态变化。"""

        topic = state.get("conversation_topic")
        if topic:
            print(f"[状态追踪] 当前话题: {topic}")
        return None

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[get_state_info, set_topic],
        system_prompt="你是一个对话管理助手，可以设置和查询当前对话话题。",
        middleware=[track_state],
    )

    print("\n--- 测试 1：查询当前状态 ---")
    result1 = agent.invoke({"messages": [("user", "当前的话题是什么？")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：设置话题 ---")
    result2 = agent.invoke(
        {"messages": [("user", "把话题设置为'Python 编程'")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
