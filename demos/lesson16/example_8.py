"""
Lesson 16 - 示例 8：自动交接 - 方式3：Supervisor 模式
源文件: lesson16_multi_agent_handoffs.py (example_8)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()
from langgraph.graph import START
from pydantic import BaseModel, Field
from typing import Literal, Optional

def example_8():
    """
    示例 8：自动交接 - 方式3：Supervisor 模式

    目标：使用 Supervisor 统一调度子代理
    知识点：
      - Supervisor 作为中心控制器
      - 子代理专注特定任务
      - Supervisor 决定调用哪个子代理
    """
    print("\n===== 示例 8：自动交接 - 方式3：Supervisor 模式 =====")
    print("✅ 一个中心代理调度所有子代理")

    from langgraph.graph import StateGraph, END, START
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph.message import add_messages
    from langchain.agents.middleware import AgentState
    from langchain.tools import tool
    from typing import NotRequired, Literal, Annotated
    from langchain_core.messages import AnyMessage

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 定义共享状态
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    class SupervisorState(AgentState):
        """Supervisor 状态。"""

        next_agent: NotRequired[Literal["researcher", "writer", "fin"]]

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 定义子代理
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    # 研究代理
    @tool
    def search_web(query: str) -> str:
        """搜索网络信息。"""
        return f"搜索结果：关于 {query} 的最新信息..."

    researcher_agent = create_agent(
        model=model,
        tools=[search_web],
        system_prompt="你是研究员，负责搜索和收集信息。",
    )

    # 写作代理
    @tool
    def write_document(topic: str) -> str:
        """撰写文档。"""
        return f"文档已完成：{topic} 的详细说明..."

    writer_agent = create_agent(
        model=model,
        tools=[write_document],
        system_prompt="你是作家，负责撰写和编辑文档。",
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 定义 Supervisor
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def supervisor_node(state: SupervisorState) -> dict:
        """Supervisor 决定下一步。"""
        messages = state["messages"]
        last_msg = messages[-1]

        content = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

        print(f"[Supervisor] 分析任务：{content[:50]}...")

        # 简单决策逻辑
        if "FIN" in content or "完成" in content:
            next_agent = "fin"
        elif any(word in content for word in ["搜索", "查找", "研究", "了解"]):
            next_agent = "researcher"
        elif any(word in content for word in ["写", "撰写", "文档", "报告"]):
            next_agent = "writer"

        else:
            # 让 Supervisor 用 LLM 决策
            next_agent = "researcher"  # 默认

        print(f"[Supervisor 决策] → {next_agent}")
        return {"next_agent": next_agent}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 构建 Supervisor 图
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 构建 Supervisor 图 ---")

    graph = StateGraph(SupervisorState)

    # 添加节点
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("researcher", researcher_agent)
    graph.add_node("writer", writer_agent)

    # Supervisor → 子代理
    graph.add_conditional_edges(
        "supervisor",
        lambda state: state.get("next_agent", "fin"),
        {"researcher": "researcher", "writer": "writer", "fin": END},
    )

    # 子代理 → Supervisor（继续调度）
    graph.add_edge("researcher", "supervisor")
    graph.add_edge("writer", "supervisor")

    # 入口
    graph.set_entry_point("supervisor")

    compiled_graph = graph.compile(checkpointer=InMemorySaver())

    print(
        """
图结构（Supervisor 模式）：
                ┌─────────────┐
                │ START       │
                └──────┬──────┘
                       ↓
                ┌─────────────┐
         ┌──────│ supervisor  │←──────┐
         │      └──────┬──────┘      │
         │             │             │
    ┌────┴────┐   ┌────┴────┐   ┌────┴────┐
    │researcher│   │ writer │   │  END    │
    └────┬────┘   └────┬────┘   └─────────┘
         │             │
         └─────────────┘
         （完成后返回 supervisor）
"""
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试 Supervisor 模式
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 测试 Supervisor 模式 ---")
    config = {"configurable": {"thread_id": "supervisor-001"}, "callbacks": [langfuse_handler]}

    print("\n[测试] 用户请求：帮我研究并写一份 AI 报告")
    result = compiled_graph.invoke(
        {"messages": [("user", "帮我研究并写一份关于 AI 的报告")]},
        config=config,
    )

    print("\n[最终结果]")
    for msg in result["messages"]:
        if hasattr(msg, "content"):
            print(f"- {msg.content[:100]}...")

    print("\n--- 关键点 ---")
    print(
        """
1. Supervisor 是中心控制器
2. 子代理完成后返回 Supervisor
3. Supervisor 可以多次调度（循环）
4. 适合复杂的多步骤任务
5. FIN 表示任务完成，退出循环
"""
    )

if __name__ == "__main__":
    example_8()
