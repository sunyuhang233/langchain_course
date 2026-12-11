"""
Lesson 08 - 示例 1：静态运行时上下文
源文件: lesson08_context_engineering.py (example_1)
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

def example_1():
    """
    示例 1：静态运行时上下文

    目标：理解静态上下文的概念和用途
    知识点：
      - 定义上下文 Schema
      - 传递上下文给 Agent
      - 工具中访问上下文
    """
    print("\n===== 示例 1：静态运行时上下文 =====")

    @dataclass
    class AppContext:
        """应用上下文：包含用户信息和设置。"""

        user_id: str
        user_name: str
        language: str = "zh"
        timezone: str = "Asia/Shanghai"

    # 工具：访问上下文
    @tool
    def get_user_greeting(runtime: ToolRuntime[AppContext]) -> str:
        """
        获取用户个性化问候语。
        """

        ctx = runtime.context
        return f"您好，{ctx.user_name}！您的用户 ID 是 {ctx.user_id}，时区：{ctx.timezone}"

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：ToolRuntime[AppContext] 泛型类型
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ToolRuntime 是一个泛型类，类型参数指定了
    # runtime.context 的具体类型。
    #
    # ToolRuntime[AppContext] 表示：
    #   runtime.context 的类型是 AppContext
    #   这提供了类型安全——IDE 可以自动补全 user_id、
    #   user_name 等属性，编译器也能检查类型错误。
    #
    # 如果不写泛型参数，runtime.context 的类型会是
    # Any 或 Optional，失去类型检查的好处。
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

    @tool
    def get_user_settings(runtime: ToolRuntime[AppContext]) -> str:
        """获取用户当前设置。"""
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 打印 runtime 所有键名和对应的值
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        print("\n--- runtime 所有键名和值 ---")
        print(f"runtime 类型: {type(runtime).__name__}")
        for key, value in runtime.__dict__.items():
            print(f"\n  {key}: {value}")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

        ctx = runtime.context
        return f"用户设置:\n- 语言: {ctx.language}\n- 时区: {ctx.timezone}"

    # 中间件：追踪状态变化
    from langchain.agents.middleware import AgentState, before_model
    from langgraph.runtime import Runtime

    @before_model
    def print_state(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        """记录状态变化。"""
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 打印 state 和 runtime 所有字段和值
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        print("\n--- state 所有字段和值 ---")
        print(f"state 类型: {type(state).__name__}")
        for key, value in state.items():
            print(f"\n  {key}: {value}")

        print("\n--- runtime 所有字段和值 ---")
        print(f"runtime 类型: {type(runtime).__name__}")
        print(f"runtime完整内容 : {runtime}")
        # 动态获取 Runtime 的所有字段（Runtime 是 Pydantic 模型）

        print(f"━━━━━━━━━━━━━━━━━━━━{runtime.context}━━━━━━━━━━━━━━━━━━")
        print(f"━━━━━━━━━━━━━━━━━━{runtime.context.user_id}━━━━━━━━━━━━━━━━━━━━")
        return None

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[get_user_greeting, get_user_settings],
        system_prompt="你是一个个性化助手，可以根据用户设置提供定制化服务。",
        context_schema=AppContext,
        middleware=[print_state],
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：context_schema 参数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # context_schema 告诉 create_agent：
    #   1. Agent 的所有工具都可以通过 runtime.context
    #      访问这个类型的实例
    #   2. 在 agent.invoke() 时，需要用 context=
    #      参数传入该类型的实例
    #
    #
    # context_schema 相当于给每个工具函数提供一个
    # "环境配置"，比如当前用户是谁、语言偏好等。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 调用时传入上下文
    result = agent.invoke(
        {"messages": [("user", "我的设置是什么？")]},
        config={"callbacks": [langfuse_handler]},
        context=AppContext(user_id="U001", user_name="张三", language="zh", timezone="Asia/Shanghai"),
    )
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
