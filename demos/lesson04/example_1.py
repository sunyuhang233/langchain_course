"""
Lesson 04 - 示例 1：静态提示词设计最佳实践
源文件: lesson04_prompts_and_middleware.py (example_1)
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

def example_1():
    """
    示例 1：静态提示词设计最佳实践

    目标：掌握高质量的静态提示词设计
    知识点：
      - 角色定义
      - 行为准则
      - 工具使用指南
    """
    print("\n===== 示例 1：静态提示词设计最佳实践 =====")

    SYSTEM_PROMPT = """你是一个专业的编程助手，专注于回答编程相关问题。

你的职责：
- 提供准确、实用的代码示例
- 解释代码的工作原理
- 指出最佳实践和潜在问题

回答要求：
- 代码必须包含详细注释
- 优先使用 Python 3.10+ 语法

如果用户的问题超出编程范围，请礼貌地引导回编程话题。"""

    @tool
    def search_code_example(language: str, topic: str) -> str:
        """
        搜索代码示例。

        参数:
            language: 编程语言（如 "python"、"javascript"）
            topic: 主题关键词

        返回:
            相关代码示例
        """
        examples = {
            ("python", "排序"): "sorted([3, 1, 2])  # 返回 [1, 2, 3]",
            ("python", "文件"): "with open('file.txt') as f: content = f.read()",
        }
        return examples.get((language, topic), f"暂无 {language} 的 {topic} 示例")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[search_code_example],
        system_prompt=SYSTEM_PROMPT,
    )

    print("\n--- 测试：编程问题 ---")
    result = agent.invoke(
        {"messages": [("user", "Python 中如何对列表排序？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
