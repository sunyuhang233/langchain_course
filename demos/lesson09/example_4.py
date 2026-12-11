"""
Lesson 09 - 示例 4：任务状态追踪
源文件: lesson09_short_term_memory.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_4():
    """
    示例 4：任务状态追踪

    目标：使用自定义 State + Command 追踪任务进度
    知识点：
      - 自定义 AgentState 扩展
      - 工具通过 Command 更新 State
      - 中间件追踪状态变化
      - 多轮对话中状态的持续
    """
    print("\n===== 示例 4：任务状态追踪 =====")

    from langchain.agents.middleware import AgentState, after_model
    from langchain.tools import ToolRuntime
    from langgraph.runtime import Runtime
    from langgraph.types import Command
    from langchain_core.messages import ToolMessage
    from typing import Any, NotRequired

    class TaskState(AgentState):
        """任务状态：追踪当前任务名和进度。"""

        current_step: NotRequired[int]
        task_name: NotRequired[str]

    # 中间件：每次模型响应后打印当前任务状态
    @after_model(state_schema=TaskState)
    def track_task_state(state: TaskState, runtime: Runtime) -> dict[str, Any] | None:
        task_name = state.get("task_name")
        current_step = state.get("current_step")
        if task_name:
            print(f"  [状态] 任务: {task_name} | 步骤: {current_step}")
        return None

    # 工具：开始任务（写入 State）
    @tool
    def start_task(task_name: str, runtime: ToolRuntime) -> Command:
        """
        开始一个新任务。

        参数:
            task_name: 任务名称
        """
        tool_call_id = runtime.tool_call_id
        return Command(
            update={
                "task_name": task_name,
                "current_step": 1,
                "messages": [
                    ToolMessage(
                        content=f"✅ 任务'{task_name}'已创建，当前进度: 第 1 步",
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

    # 工具：完成任务步骤（更新 State）
    @tool
    def complete_step(step_number: int, runtime: ToolRuntime) -> Command:
        """
        完成任务的某个步骤。

        参数:
            step_number: 步骤编号
        """
        state = runtime.state
        current_task = state.get("task_name", "未知任务")
        tool_call_id = runtime.tool_call_id
        next_step = step_number + 1
        return Command(
            update={
                "current_step": next_step,
                "messages": [
                    ToolMessage(
                        content=f"✅ 步骤 {step_number} 已完成，{current_task} 当前进度: 第 {next_step} 步",
                        tool_call_id=tool_call_id,
                    )
                ],
            }
        )

    # 工具：查询当前进度（只读 State）
    @tool
    def get_progress(runtime: ToolRuntime) -> str:
        """获取当前任务进度。"""
        state = runtime.state
        task_name = state.get("task_name")
        current_step = state.get("current_step")
        if task_name:
            return f"当前任务: {task_name}，已完成 {current_step} 步"
        return "暂无进行中的任务"

    checkpointer = InMemorySaver()

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[start_task, complete_step, get_progress],
        system_prompt="""你是一个任务管理助手。
帮助用户创建任务并追踪进度。
使用工具来更新任务状态。""",
        checkpointer=checkpointer,
        middleware=[track_task_state],
    )

    config = {"configurable": {"thread_id": "task_001"}}

    print("\n--- 第 1 轮：创建任务 ---")
    result1 = agent.invoke(
        {"messages": [("user", "帮我创建一个'学习 Python'的任务")]},
        config={**config, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 第 2 轮：完成第 1 步 ---")
    result2 = agent.invoke(
        {"messages": [("user", "完成第 1 步")]},
        config={**config, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

    print("\n--- 第 3 轮：查询进度 ---")
    result3 = agent.invoke(
        {"messages": [("user", "我现在进度如何？")]},
        config={**config, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result3['messages'][-1].content}")

    print("\n--- 第 4 轮：完成第 2 步 ---")
    result4 = agent.invoke(
        {"messages": [("user", "完成第 2 步")]},
        config={**config, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result4['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
