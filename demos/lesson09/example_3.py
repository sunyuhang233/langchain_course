"""
Lesson 09 - 示例 3：对话摘要与记忆优化
源文件: lesson09_short_term_memory.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：对话摘要与记忆优化

    目标：优化长对话的记忆管理
    知识点：
      - 对话长度管理
      - 消息压缩
      - 关键信息提取
    """
    print("\n===== 示例 3：对话摘要与记忆优化 =====")

    from langchain.agents.middleware import before_model, AgentState
    from langgraph.runtime import Runtime
    from typing import Any

    # 中间件：限制消息数量，防止上下文过长
    @before_model(can_jump_to=["end"])
    #                  └─ can_jump_to= 参数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：can_jump_to=["end"]
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 指定中间件可以跳转到的节点列表。
    #
    # 当中间件返回 jump_to 时，Agent 图会跳过后续的
    # 节点，直接跳转到这里指定的节点。
    #
    # can_jump_to=["end"] 表示此中间件有权提前
    # 结束当前图的执行（例如：对话过长时拦截）。
    #
    # 如果不设置 can_jump_to，中间件即使返回 jump_to
    # 也不会生效，图会继续正常执行。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def limit_conversation_length(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        """当消息过多时，提醒用户开始新对话。"""
        from langchain.messages import AIMessage

        if len(state["messages"]) > 6:
            return {"messages": [AIMessage("对话历史较长，建议开始新的对话以保持上下文清晰。")], "jump_to": "end"}
        return None

    checkpointer = (
        InMemorySaver()
    )  # MemorySaver()是老版本写法 LangGraph 在新版本中将 MemorySaver 重命名为 InMemorySaver，命名更清晰（InMemory 明确表达"内存中"的意思

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.5, max_tokens=300)

    agent = create_agent(
        model=model,
        system_prompt="你是一个聊天助手。如果对话很长，主动建议用户开启新对话。",
        checkpointer=checkpointer,
        middleware=[limit_conversation_length],
    )

    print("\n--- 多轮对话测试 ---")
    for i in range(4):
        result = agent.invoke(
            {"messages": [("user", f"这是第 {i+1} 轮对话")]},
            config={"configurable": {"thread_id": "long_chat_001"}, "callbacks": [langfuse_handler]},
        )
        print(f"轮次 {i+1}: {len(result['messages'])} 条消息,AI回复内容：{result['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
