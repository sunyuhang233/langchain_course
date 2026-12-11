"""
Lesson 22 - 示例 4：CompiledSubAgent - 复杂子代理
源文件: lesson22_deepagents_subagents.py (example_4)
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

def example_4():
    """
    示例 4：CompiledSubAgent - 复杂子代理

    目标：掌握使用预编译 LangGraph 图作为子代理
    知识点：
      - CompiledSubAgent 的使用场景
      - 创建自定义 LangGraph 图
      - 封装为子代理
    """
    print("\n===== 示例 4：CompiledSubAgent - 复杂子代理 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # CompiledSubAgent：复杂场景
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 当字典格式不足以满足需求时，可使用预编译的
    # LangGraph 图作为子代理
    #
    # 使用场景：
    #   - 需要复杂的状态管理
    #   - 需要自定义图结构
    #   - 需要条件分支、循环等高级流程
    #   - 复用已有的 LangGraph 应用
    #
    # 要求：
    #   - 图必须有 "messages" 状态键
    #   - 必须调用 .compile() 编译
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    from langgraph.graph import StateGraph, START, END, add_messages
    from typing import TypedDict, Annotated
    import operator
    from langchain.messages import HumanMessage, AIMessage

    # 定义状态
    class AgentState(TypedDict):
        messages: Annotated[list, add_messages]  # operator.add
        analysis_result: str

    # 创建自定义图：数据分析专用
    def analyze_node(state: AgentState):
        """分析节点：执行复杂分析逻辑"""
        messages = state["messages"]
        last_message = messages[-1].content if messages else ""

        # 模拟复杂分析
        result = f"深度分析结果：{last_message[:50]}... [分析完成]"

        return {"analysis_result": result, "messages": [AIMessage(content=result)]}

    # 构建图
    workflow = StateGraph(AgentState)
    workflow.add_node("analyze", analyze_node)

    workflow.add_edge(START, "analyze")
    workflow.add_edge("analyze", END)

    # 编译图
    compiled_graph = workflow.compile()

    model = init_chat_model("glm-5", model_provider="openai", temperature=0.3)

    # 封装为 CompiledSubAgent
    data_analyzer_subagent = CompiledSubAgent(
        name="advanced-data-analyzer",
        description="专门用于复杂数据分析任务，使用自定义图结构",
        runnable=compiled_graph,
    )

    agent = create_deep_agent(
        model=model,
        subagents=[data_analyzer_subagent],
        system_prompt="""你是ai助手回答用户问题。
复杂数据分析任务请委托给 advanced-data-analyzer 子代理。""",
    )

    config = {"callbacks": [langfuse_handler]}

    # 测试：使用 CompiledSubAgent
    print("\n--- 测试：使用 CompiledSubAgent 进行复杂分析 ---")
    result = agent.invoke(
        {"messages": [HumanMessage("请查询2025 年 AI 创业情况，分析一下数据。")]},
        config=config,
    )

    print(f"\n分析结果:\n{result['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
