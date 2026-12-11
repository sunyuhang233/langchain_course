"""
Lesson 04 - 示例 5：wrap_model_call - 模型调用包装
源文件: lesson04_prompts_and_middleware.py (example_5)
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

def example_5():
    """
    示例 5：wrap_model_call - 模型调用包装

    目标：掌握 wrap_model_call 中间件
    知识点：
      - 拦截模型调用
      - 实现重试逻辑
      - 动态模型选择
    """
    print("\n===== 示例 5：wrap_model_call - 模型调用包装 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @wrap_model_call 装饰器
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 完全控制模型调用过程的中间件。
    # 接收 ModelRequest 和 handler 可调用对象。
    # 必须调用 handler(request)，否则模型不会执行。
    #
    # handler 的作用（责任链模式）：
    #   - 单个 wrap_model_call 时，handler 指向实际模型调用
    #   - 多个时，handler 指向下一个中间件，形成链式调用
    #   - A(handler(B(handler(C(handler(request)))))
    #
    # request.override(model=...) 创建新请求副本，替换指定字段。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    @wrap_model_call
    def retry_on_failure(
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        """模型调用失败时自动重试。"""
        max_retries = 3
        for attempt in range(1, max_retries + 1):
            try:
                print(f"[重试中间件] 第 {attempt} 次尝试")
                return handler(request)
            except Exception as e:
                if attempt == max_retries:
                    print(f"[重试中间件] 达到最大重试次数: {e}")
                    raise
                print(f"[重试中间件] 失败，准备重试: {e}")

    simple_model = init_chat_model(
        "doubao-seed-2.0-lite",
        model_provider="openai",
        temperature=0.3,
    )
    advanced_model = init_chat_model(
        "glm4.7",
        model_provider="openai",
        temperature=0.7,
    )

    @wrap_model_call
    def dynamic_model_selector(
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        """根据对话长度选择模型。"""
        if len(request.state["messages"]) > 10:
            print("[动态模型] 使用高级模型（长对话）")
            selected_model = advanced_model
        else:
            print("[动态模型] 使用简单模型（短对话）")
            selected_model = simple_model

        return handler(request.override(model=selected_model))

    @tool
    def calculate_complexity(problem: str) -> str:
        """评估问题复杂度。"""
        return f"问题 '{problem}' 的复杂度：中等"

    agent = create_agent(
        model=simple_model,
        tools=[calculate_complexity],
        system_prompt="你是一个问题分析助手。",
        middleware=[retry_on_failure, dynamic_model_selector],
    )

    print("\n--- 测试：动态模型选择 ---")
    result = agent.invoke(
        {"messages": [("user", "帮我分析一下：如何设计一个分布式系统？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
