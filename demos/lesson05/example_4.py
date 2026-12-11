"""
Lesson 05 - 示例 4：Agent 状态管理
源文件: lesson05_agent_basics.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from typing import Any
from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from langchain.agents.middleware import AgentState, Runtime
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_4():
    """
    示例 4：Agent 状态管理

    目标：掌握 Agent 状态的读取和修改
    知识点：
      - 访问 Agent 内部状态
      - 自定义状态字段
      - 状态持久化基础
    """
    print("\n===== 示例 4：Agent 状态管理 =====")

    from langchain.agents.middleware import after_model
    from typing_extensions import NotRequired

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：CustomAgentState(AgentState) 与 NotRequired
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # AgentState 是 LangGraph 的内置状态类型，
    # 默认包含 messages 字段（消息历史）。
    #
    # 通过继承 AgentState 可以添加自定义字段：
    #   class CustomAgentState(AgentState):
    #       tool_call_count: NotRequired[int]
    #
    # NotRequired 的含义：
    #   - 来自 typing_extensions，类似 TypedDict 中的 Optional
    #   - 表示这个字段不是必须存在的，可以不存在于状态中
    #   - 访问时需要用 state.get("tool_call_count", 0) 而非 state["tool_call_count"]
    #   - 这样避免 KeyError，因为 Agent 初始化时可能没有这个字段
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    class CustomAgentState(AgentState):
        tool_call_count: NotRequired[int]
        user_preference: NotRequired[str]

    # 中间件：统计工具调用次数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：@after_model(state_schema=CustomAgentState)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @after_model 是中间件装饰器，在模型生成消息后执行。
    #
    # 执行时机：
    #   模型生成消息 -> @after_model 中间件 -> 进入下一步
    #
    # state_schema 参数：
    #   指定中间件使用的状态类型。
    #   传入 CustomAgentState 后，state 参数就会有
    #   tool_call_count 和 user_preference 的类型提示。
    #
    # 返回值：
    #   返回 dict -> 更新状态中的对应字段
    #   返回 None -> 不修改状态
    #
    # 其他中间件装饰器：
    #   @before_model  -> 模型调用前执行
    #   @after_model   -> 模型调用后执行
    #   @before_tool    -> 工具调用前执行
    #   @after_tool    -> 工具调用后执行
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    @after_model(state_schema=CustomAgentState)
    def track_tool_usage(state: CustomAgentState, runtime: Runtime) -> dict[str, Any] | None:
        """统计工具调用次数。"""
        # 计算本轮新增的工具调用
        tool_calls = state.get("tool_call_count", 0)
        for msg in state["messages"]:
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                tool_calls += len(msg.tool_calls)


        return {"tool_call_count": tool_calls}
        return None

    # 工具
    @tool
    def search_info(query: str) -> str:
        """搜索信息。"""
        return f"关于 '{query}' 的信息..."

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model, tools=[search_info], system_prompt="你是一个信息查询助手。", middleware=[track_tool_usage]
    )

    print("\n--- 测试：状态追踪 ---")
    result = agent.invoke(
        {"messages": [("user", "搜索 Python"), ("user", "再搜索一下 Java")]}, config={"callbacks": [langfuse_handler]}
    )

    print(f"工具调用次数: {result.get('tool_call_count', 0)}")
    print(f"消息总数: {len(result['messages'])}")

if __name__ == "__main__":
    example_4()
