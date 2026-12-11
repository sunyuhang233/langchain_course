"""
Lesson 05 - 示例 2：create_agent 参数详解
源文件: lesson05_agent_basics.py (example_2)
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

def example_2():
    """
    示例 2：create_agent 参数详解

    目标：掌握 create_agent 的所有关键参数
    知识点：
      - model：模型配置
      - tools：工具列表
      - system_prompt：系统提示
      - middleware：中间件
      - name：Agent 名称
    """
    print("\n===== 示例 2：create_agent 参数详解 =====")

    # 工具
    @tool
    def get_time() -> str:
        """获取当前时间。"""
        from datetime import datetime

        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 中间件
    from langchain.agents.middleware import before_model
    from langgraph.runtime import Runtime
    from typing import Any

    @before_model
    def add_timestamp(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        """在每条消息前添加时间戳。"""
        print(f"[中间件] 处理消息，当前状态消息数: {len(state['messages'])}")
        return None

    # 创建带所有参数的 Agent
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.5)

    agent = create_agent(
        model=model,  # 模型实例
        tools=[get_time],  # 工具列表
        system_prompt="你是一个时间助手。",  # 系统提示
        middleware=[add_timestamp],  # 中间件
        name="time_assistant",  # Agent 名称（用于多 Agent 系统）
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：name="time_assistant" 参数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # name 是 Agent 的标识符，主要用于多 Agent 系统中区分不同 Agent。
    #
    # 作用：
    #   1. 日志和调试时标识是哪个 Agent 在执行
    #   2. 在多 Agent 编排中，用于路由和引用
    #   3. LangFuse 等追踪工具会用 name 标记 trace
    #
    # 如果只有一个 Agent，name 可以省略。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- 测试：完整参数 Agent ---")
    result = agent.invoke({"messages": [("user", "现在几点了？")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
