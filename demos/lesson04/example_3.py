"""
Lesson 04 - 示例 3：AgentState 和 Runtime 详解
源文件: lesson04_prompts_and_middleware.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from langchain.agents.middleware import (
    before_agent,
    before_model,
    after_model,
    after_agent,
    wrap_model_call,
    wrap_tool_call,
    dynamic_prompt,
    ModelRequest,
    ModelResponse,
    AgentState,
)
from langgraph.runtime import Runtime
from typing import Any, Callable
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：AgentState 和 Runtime 详解

    目标：理解中间件的两个核心参数
    知识点：
      - AgentState 是什么（3 个内置字段）
      - Runtime 是什么（context、model 属性）
      - 如何在中间件中读写它们
      - AgentState / Runtime / ToolRuntime 对比
    """
    print("\n===== 示例 3：AgentState 和 Runtime 详解 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # AgentState 是什么？
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # AgentState 是 LangChain 中间件的"内存"。
    # 它是一个 TypedDict（类型化字典），在 Agent 整个生命周期中存在。
    # 每次模型调用前后，中间件都能读写这个状态。
    #
    # 源码定义（来自 LangChain）：
    #   class AgentState(TypedDict, Generic[ResponseT]):
    #       messages: Required[Annotated[list[AnyMessage], add_messages]]
    #       jump_to: NotRequired[Annotated[JumpTo | None, ...]]
    #       structured_response: NotRequired[Annotated[ResponseT, ...]]
    #
    # 内置字段（共 3 个）：
    #
    #   1. messages（必需）
    #      类型: list[AnyMessage]
    #      含义: 对话历史列表
    #      特点: 新消息追加而非替换（add_messages reducer）
    #
    #   2. jump_to（可选）
    #      类型: "tools" | "model" | "end" | None
    #      含义: 由中间件设置，控制执行流跳转
    #        "tools" → 跳转到工具节点
    #        "model" → 跳转到模型节点
    #        "end"   → 终止 Agent
    #
    #   3. structured_response（可选）
    #      类型: 由 response_format 参数决定
    #      含义: 存放解析后的结构化对象
    #
    # 扩展自定义字段：
    #   class DemoState(AgentState):
    #       call_count: NotRequired[int]
    #
    # 访问方式：
    #   state["messages"]            # 读取内置字段
    #   state.get("call_count", 0)   # 安全访问自定义字段
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Runtime 是什么？
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Runtime 是 Agent 执行时的"运行时环境"对象。
    # 每次 agent.invoke() 或 agent.stream() 调用时创建。
    # 中间件和动态提示词通过它访问执行环境。
    #
    # 核心属性：
    #   runtime.context  - 用户自定义上下文
    #                      （通过 invoke 的 context= 参数传入）
    #   runtime.model    - 当前使用的模型实例
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # AgentState / Runtime / ToolRuntime 对比
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # 对比项           AgentState            Runtime              ToolRuntime
    # ------------------------------------------------------------------------
    # 含义             Agent 的内存状态        Agent 执行时的运行环境  工具执行时的运行环境
    #                  (TypedDict 字典)        (对象)               (对象)
    # 生命周期          整个 Agent 执行期间      单次 invoke/stream    单次工具调用期间
    # ------------------------------------------------------------------------
    # 内置属性          1. messages (必需)     1. context            1. context
    #                  2. jump_to (可选)       2. model              2. state
    #                  3. structured_response                        3. stream_writer
    # ------------------------------------------------------------------------
    # 使用场景          中间件读写 Agent 状态    中间件访问上下文        工具内访问 Agent 状态
    # 创建方式          LangChain 自动创建       LangChain 自动创建     LangChain 自动注入
    # ------------------------------------------------------------------------
    # 使用示例          @before_model           @before_model         @tool
    #                  def mw(state, rt):      def mw(state, rt):    def tool(x, rt):
    #                      msgs = state[           ctx = rt.context      ctx = rt.context
    #                        "messages"]                                  msgs = rt.state[
    #                                                               "messages"]
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    from typing_extensions import NotRequired
    from dataclasses import dataclass

    # 定义用户上下文类
    @dataclass
    class DemoContext:
        user_id: str
        verbose: bool = True

    # 扩展 AgentState，添加自定义字段
    class DemoState(AgentState):
        call_count: NotRequired[int]  # 记录模型调用次数
        # NotRequired 表示这个字段是可选的，可能不存在

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @before_model 中间件
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 模型调用前执行。可以读取/修改 AgentState。
    # 函数签名固定为: def mw(state: AgentState, runtime: Runtime)
    # 返回值:
    #   None       → 不修改状态，继续执行
    #   dict       → 合并到 AgentState（如 {"call_count": 1}）
    #   {"jump_to": "end"} → 立即终止 Agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    @before_model(state_schema=DemoState)
    def count_calls(state: DemoState, runtime: Runtime) -> dict[str, Any] | None:
        """统计模型调用次数。"""
        # 读取内置字段
        msg_count = len(state["messages"])
        # 安全访问自定义字段
        current = state.get("call_count", 0)
        # 访问 Runtime 上下文
        user_id = runtime.context.user_id if runtime.context else "unknown"

        if runtime.context and runtime.context.verbose:
            print(f"[count_calls] 用户 {user_id}, 消息数: {msg_count}, " f"调用次数: {current}")
        # 返回字典会合并到 AgentState
        return {"call_count": current + 1}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @after_model 中间件
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 模型调用后执行。用于统计、日志等后处理。
    # 执行顺序：按声明的**反序**执行。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    @after_model(state_schema=DemoState)
    def show_result(state: DemoState, runtime: Runtime) -> dict[str, Any] | None:
        """显示模型返回结果。"""
        last_msg = state["messages"][-1]
        content = last_msg.content if hasattr(last_msg, "content") else ""
        total = state.get("call_count", 0)
        print(f"[show_result] 回复长度: {len(content)} 字符, " f"累计调用: {total} 次")
        return None

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @before_agent 和 @after_agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @before_agent: Agent 执行前执行，整个生命周期只一次
    # @after_agent:  Agent 执行后执行，整个生命周期只一次
    # 与 before_model/after_model 的区别：
    #   - before/after_model 在 ReAct 循环中可能执行多次
    #   - before/after_agent 只在 Agent 开始/结束时执行一次
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    @before_agent(state_schema=DemoState)
    def init_state(state: DemoState, runtime: Runtime) -> dict[str, Any] | None:
        """Agent 启动时初始化。"""
        print("[before_agent] Agent 开始执行")
        return None

    @after_agent(state_schema=DemoState)
    def cleanup_state(state: DemoState, runtime: Runtime) -> dict[str, Any] | None:
        """Agent 完成时清理。"""
        total = state.get("call_count", 0)
        print(f"[after_agent] Agent 执行完成，总调用次数: {total}")
        return None

    @tool
    def demo_tool(query: str) -> str:
        """演示工具。"""
        return f"演示结果: {query}"

    model = init_chat_model(
        "doubao-seed-2.0-lite",
        model_provider="openai",
        temperature=0.5,
    )

    agent = create_agent(
        model=model,
        tools=[demo_tool],
        system_prompt="你是一个演示助手。",
        middleware=[init_state, count_calls, show_result, cleanup_state],
        context_schema=DemoContext,
    )

    print("\n--- 测试：AgentState 和 Runtime 演示 ---")
    result = agent.invoke(
        {"messages": [("user", "你好")]},
        config={"callbacks": [langfuse_handler]},
        context=DemoContext(user_id="user_001", verbose=True),
    )
    print(f"\n最终 call_count: {result.get('call_count', 0)}")
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
