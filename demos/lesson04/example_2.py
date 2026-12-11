"""
Lesson 04 - 示例 2：动态提示词 - 根据上下文生成提示
源文件: lesson04_prompts_and_middleware.py (example_2)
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

def example_2():
    """
    示例 2：动态提示词 - 根据上下文生成提示

    目标：使用 @dynamic_prompt 装饰器创建动态提示词
    知识点：
      - @dynamic_prompt 装饰器
      - 根据运行时上下文生成提示
    """
    print("\n===== 示例 2：动态提示词 =====")

    from dataclasses import dataclass

    @dataclass
    class UserContext:
        """用户上下文。"""

        user_level: str  # "beginner", "intermediate", "expert"

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @dynamic_prompt 装饰器
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 将普通函数转换为动态提示词中间件。
    # 在每次模型调用前执行，返回一个字符串作为提示词。
    #
    # 函数签名：
    #   @dynamic_prompt
    #   def my_prompt(request: ModelRequest) -> str:
    #       return "生成的提示词"
    #
    # request 对象：
    #   - request.state: AgentState（对话状态）
    #   - request.runtime: Runtime（运行时环境）
    #     - request.runtime.context: 用户自定义上下文
    # 返回值：str - 本次模型调用的系统提示词
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    @dynamic_prompt
    def generate_adaptive_prompt(request: ModelRequest) -> str:
        """根据用户水平生成适应性提示词。"""
        user_level = "beginner"
        if request.runtime and request.runtime.context:
            user_level = request.runtime.context.user_level

        base_prompt = "你是一个 Python 编程教师。"

        if user_level == "beginner":
            return f"""{base_prompt}
用户水平：初学者
- 使用简单易懂的语言，避免专业术语
- 提供详细的逐步解释和类比"""
        elif user_level == "intermediate":
            return f"""{base_prompt}
用户水平：中级
- 可以使用专业术语
- 关注最佳实践和设计模式"""
        else:
            return f"""{base_prompt}
用户水平：专家
- 深入讨论底层原理和架构设计"""

    @tool
    def explain_concept(concept: str) -> str:
        """解释编程概念。"""
        explanations = {
            "装饰器": "装饰器是 Python 中修改函数行为的高级功能。",
            "闭包": "闭包是函数和其引用环境的组合。",
        }
        return explanations.get(concept, f"暂无 {concept} 的解释")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.5)

    agent = create_agent(
        model=model,
        tools=[explain_concept],
        middleware=[generate_adaptive_prompt],
    )

    print("\n--- 测试 1：初学者模式 ---")
    result1 = agent.invoke(
        {"messages": [("user", "什么是装饰器？")]},
        config={"callbacks": [langfuse_handler]},
        context=UserContext(user_level="beginner"),
    )
    print(f"AI: {result1['messages'][-1].content[:200]}...")

    print("\n--- 测试 2：专家模式 ---")
    result2 = agent.invoke(
        {"messages": [("user", "什么是装饰器？")]},
        config={"callbacks": [langfuse_handler]},
        context=UserContext(user_level="expert"),
    )
    print(f"AI: {result2['messages'][-1].content[:200]}...")

if __name__ == "__main__":
    example_2()
