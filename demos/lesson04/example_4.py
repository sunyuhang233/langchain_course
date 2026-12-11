"""
Lesson 04 - 示例 4：中间件 - 7 种 hook 完整生命周期
源文件: lesson04_prompts_and_middleware.py (example_4)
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

def example_4():
    """
    示例 4：中间件 - 7 种 hook 完整生命周期

    目标：掌握 LangChain 中间件的所有 hook 类型
    知识点：
      - 7 种装饰器的执行时机和返回值
      - wrap_model_call 的责任链模式
      - wrap_tool_call 的工具包装
    """
    print("\n===== 示例 4：中间件 - 7 种 hook 完整生命周期 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangChain 中间件完整生命周期
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # Agent 执行流程：
    #
    #   before_agent（整个生命周期只执行一次）
    #     ↓
    #   ReAct 循环（可能多次）：
    #     wrap_model_call（包装整个模型调用，洋葱模型）
    #       ↓
    #       before_model（每次模型调用前）
    #         ↓
    #         模型调用
    #         ↓
    #       after_model（每次模型调用后）
    #         ↓
    #       如果需要工具：
    #         wrap_tool_call → 工具执行
    #     ↓
    #     继续循环或结束
    #     ↓
    #   after_agent（整个生命周期只执行一次）
    #
    # 7 种装饰器：
    #   1. @before_agent     →  Agent 执行前（只一次）
    #   2. @before_model     →  每次模型调用前
    #   3. @after_model      →  每次模型调用后
    #   4. @after_agent      →  Agent 执行后（只一次）
    #   5. @wrap_model_call  →  包装整个模型调用链
    #   6. @wrap_tool_call   →  包装整个工具调用链
    #   7. @dynamic_prompt   →  动态生成提示词
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 7 种装饰器对比：
    #
    # 装饰器              执行时机                  函数签名                     返回值
    # ─────────────────────────────────────────────────────────────────────────
    # @before_agent       Agent 执行前(只一次)      def mw(state, runtime)       dict|None
    # @before_model       每次模型调用前            def mw(state, runtime)       dict|None
    # @after_model        每次模型调用后            def mw(state, runtime)       dict|None
    # @after_agent        Agent 执行后(只一次)      def mw(state, runtime)       dict|None
    # @wrap_model_call    包装整个模型调用链         def mw(request, handler)     ModelResponse
    # @wrap_tool_call     包装整个工具调用链         def mw(request, handler)     Any
    # @dynamic_prompt     动态生成提示词            def mw(request) -> str       str
    #
    # 特殊参数：
    #   can_jump_to=["end"]  →  @before_agent 和 @before_model 可声明跳转目标
    #   state_schema=CustomState  → 指定自定义状态类型
    #   tools=[]  → 注册额外工具
    #
    # 多中间件执行顺序（middleware=[a, b, c]）：
    #   a.before → b.before → c.before → 模型 → c.after → b.after → a.after
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 1. @before_agent - Agent 启动初始化
    @before_agent
    def init_logging(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        """Agent 启动前的初始化。"""
        print(f"[before_agent] Agent 开始，初始消息数: {len(state['messages'])}")
        return None

    # 2. @before_model - 每次模型调用前
    @before_model
    def log_before_call(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        """每次模型调用前记录日志。"""
        print(f"[before_model] 即将调用模型，消息数: {len(state['messages'])}")
        return None

    # 3. @after_model - 每次模型调用后
    @after_model
    def log_after_call(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        """每次模型调用后记录日志。"""
        last_message = state["messages"][-1]
        content_len = len(last_message.content) if hasattr(last_message, "content") else 0
        print(f"[after_model] 模型返回，内容长度: {content_len}")
        return None

    # 4. @after_agent - Agent 执行完成后
    @after_agent
    def final_cleanup(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        """Agent 完成后的清理工作。"""
        print(f"[after_agent] Agent 执行完成，总消息数: {len(state['messages'])}")
        return None

    @tool
    def get_tip(topic: str) -> str:
        """获取编程小技巧。"""
        tips = {
            "python": "Python 中使用 walrus operator (:=) 可以简化代码。",
            "git": "使用 git rebase -i 可以整理提交历史。",
        }
        return tips.get(topic.lower(), f"暂无 {topic} 的技巧")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.5)

    agent = create_agent(
        model=model,
        tools=[get_tip],
        system_prompt="你是一个编程技巧分享助手。",
        middleware=[init_logging, log_before_call, log_after_call, final_cleanup],
    )

    print("\n--- 测试：中间件完整生命周期 ---")
    result = agent.invoke(
        {"messages": [("user", "分享一个 Python 小技巧")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"\nAI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
