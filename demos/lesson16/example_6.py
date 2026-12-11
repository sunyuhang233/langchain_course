"""
Lesson 16 - 示例 6：自动交接 - 方式1：Command(goto) 直接跳转
源文件: lesson16_multi_agent_handoffs.py (example_6)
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

def example_6():
    """
    示例 6：自动交接 - 方式1：Command(goto) 直接跳转

    目标：使用 Command 的 goto 参数实现真正的自动交接
    知识点：
      - Command(goto="agent_name") 跳转到指定代理
      - 构建多节点图，将所有代理放入同一个图
      - 工具返回 Command 控制流程跳转
    """
    print("\n===== 示例 6：自动交接 - 方式1：Command(goto) 直接跳转 =====")
    print("✅ 这是真正的自动交接！工具返回后会自动跳转")
    print(AUTO_HANDOFF_COMPARISON)  # 打印三种方式对比

    from langgraph.graph import StateGraph, END, START
    from langgraph.types import Command
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph.message import add_messages
    from langchain.tools import ToolRuntime, tool
    from langchain.messages import ToolMessage
    from langchain.agents.middleware import AgentState
    from typing import NotRequired, Literal, Annotated
    from langchain_core.messages import AnyMessage

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 定义共享状态
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    class MultiAgentState(AgentState):
        """多代理共享状态。"""

        messages: Annotated[list[AnyMessage], add_messages]
        current_agent: NotRequired[str]
        query_type: NotRequired[str]

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 定义交接工具
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    @tool
    def transfer_to_technical(runtime: ToolRuntime, issue_type: str) -> Command:
        """转接到技术支持。"""
        print(f"[交接触发] 从客服转接到技术支持，问题类型：{issue_type}")

        # 方式1：使用 goto 直接跳转到目标节点
        return Command(
            graph=Command.PARENT,  # ← 关键：从子图跳转到父图的节点
            goto="technical_agent",  # ← 直接指定目标节点，自动交接！
            update={
                "messages": [
                    ToolMessage(
                        content=f"已转接技术支持，问题类型：{issue_type}",
                        tool_call_id=runtime.tool_call_id,
                    )
                ],
                "current_agent": "technical_agent",
                "query_type": issue_type,
            },
        )

    @tool
    def diagnose_issue(error_code: str) -> str:
        """诊断技术问题。"""
        issues = {"E001": "网络超时", "E002": "DNS错误", "E003": "SSL证书过期"}
        return f"诊断结果：{issues.get(error_code, '未知错误')}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 构建多节点图（使用 goto 直接跳转，无需条件边）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 构建多节点图（goto 直接跳转）---")

    # 创建客服节点
    customer_service_agent = create_agent(
        model=model,
        tools=[transfer_to_technical],
        system_prompt="你是客服，遇到技术问题使用 transfer_to_technical 转接。",
    )

    # 创建技术支持节点
    technical_agent = create_agent(
        model=model,
        tools=[diagnose_issue],
        system_prompt="你是技术支持，诊断用户的技术问题。",
    )

    # 构建 StateGraph
    graph = StateGraph(MultiAgentState)
    graph.add_node("customer_service", customer_service_agent)
    graph.add_node("technical_agent", technical_agent)

    # 入口边
    graph.add_edge(START, "customer_service")

    # 默认结束边（当不触发 goto 时）
    graph.add_edge("customer_service", END)

    # 技术支持后结束
    graph.add_edge("technical_agent", END)

    # 编译图
    compiled_graph = graph.compile(checkpointer=InMemorySaver())

    print(
        """
图结构（goto 直接跳转）：
┌─────────────┐
│ START       │
└──────┬──────┘
       ↓
┌─────────────┐     Command(goto="technical_agent")
│ customer_   │ ───────────────────────────────────────→
│ service     │                                      │
└──────┬──────┘                                      │
       │ (默认边，无 goto 时执行)                      │
       ↓                                              ↓
  ┌───────┐                                  ┌─────────────┐
  │ END   │                                  │ technical_  │
  └───────┘                                  │ agent       │
                                             └──────┬──────┘
                                                    ↓
                                               ┌───────┐
                                               │ END   │
                                               └───────┘

关键：工具返回 Command(graph=Command.PARENT, goto="technical_agent")
LangGraph 自动跳转到 technical_agent，忽略默认边。
"""
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试自动交接
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 测试自动交接 ---")
    config = {"configurable": {"thread_id": "auto-handoff-001"}, "callbacks": [langfuse_handler]}

    # 第一轮：普通咨询（不触发交接）
    print("\n[第1轮] 普通咨询")
    result1 = compiled_graph.invoke(
        {"messages": [("user", "你好，我想咨询一下产品")]},
        config=config,
    )
    print(f"客服回复：{result1['messages'][-1].content}")

    # 第二轮：技术问题（触发自动交接）
    print("\n[第2轮] 技术问题 - 自动交接到技术支持")
    result2 = compiled_graph.invoke(
        {"messages": [("user", "我遇到错误 E001，连接不上")]},
        config=config,
    )
    print(f"最终回复：{result2['messages'][-1].content}")
    print(f"当前代理：{result2.get('current_agent', '未设置')}")

    print("\n--- 关键点 ---")
    print(
        """
1. 工具返回 Command(graph=Command.PARENT, goto="technical_agent")
2. LangGraph 自动跳转到 technical_agent 节点
3. 无需条件边，goto 直接指定目标
4. graph=Command.PARENT 是关键，从子图跳转到父图节点
5. 这是真正的自动交接！
"""
    )

if __name__ == "__main__":
    example_6()
