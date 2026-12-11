"""
Lesson 02 - 示例 4：流式输出（Streaming）
源文件: lesson02_models_and_messages.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_4():
    """
    示例 4：流式输出（Streaming）

    目标：实现实时输出，提升用户体验
    知识点：
      - stream() 方法
      - 实时显示生成内容
      - 流式输出的应用场景
    """
    print("\n===== 示例 4：流式输出 =====")

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai")

    # 创建 Agent
    agent = create_agent(model=model, system_prompt="你是一个有创意的作家，擅长写短篇故事。")

    # 流式调用 Agent
    print("\n--- 流式输出开始 ---")
    print("用户: 写一个关于 AI 的短篇故事（流式显示）")
    print("\nAI: ", end="", flush=True)

    # 使用 stream() 方法实现流式输出
    for chunk in agent.stream(
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：agent.stream() 方法
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # invoke() 是阻塞式，等待完整输出后才返回。
        # stream() 是流式，在模型生成过程中逐步返回中间结果。
        # 适合实时展示、聊天界面等需要即时反馈的场景。
        # 返回值是一个生成器，需要用 for 循环迭代。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        {"messages": [("user", "写一个关于 AI 的短篇故事，20 字以内")]},
        stream_mode="messages",
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：stream_mode="messages"
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 指定流式输出的模式。可选值：
        #   "messages" - 每次返回完整的消息对象（含工具调用、最终回复）
        #   "updates"  - 每次返回状态图的增量更新（按节点分组）
        #   "values"   - 每次返回完整的当前状态
        #   "costom"
        #   "debug"    - 返回调试信息（节点名、执行时间等）
        # "messages" 是最常用模式，逐字/逐句显示内容。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        version="v2",
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：version="v2"
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # LangGraph 流式 API 的版本标识。v2 是当前推荐
        # 版本，提供更一致的数据结构。如果省略，可能使用
        # 旧版 v1（数据结构不同）。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        config={"callbacks": [langfuse_handler]},
    ):
        # print(chunk)
        # {
        #     "type": "messages",
        #     "ns": (),
        #     "data": (
        #         AIMessageChunk(
        #             content="",
        #             additional_kwargs={"reasoning_content": "一共"},
        #             response_metadata={"model_provider": "openai"},
        #             id="lc_run--019d729f-ebe6-7992-9b3c-df8b1daf9303",
        #             tool_calls=[],
        #             invalid_tool_calls=[],
        #             tool_call_chunks=[],
        #         ),
        #         {
        #             "ls_integration": "langchain_chat_model",
        #             "langgraph_step": 1,
        #             "langgraph_node": "model",
        #             "langgraph_triggers": ("branch:to:model",),
        #             "langgraph_path": ("__pregel_pull", "model"),
        #             "langgraph_checkpoint_ns": "model:bae59fa4-95b9-b206-cdc5-6c07c96ba89d",
        #             "checkpoint_ns": "model:bae59fa4-95b9-b206-cdc5-6c07c96ba89d",
        #             "ls_provider": "openai",
        #             "ls_model_name": "doubao-seed-2.0-lite",
        #             "ls_model_type": "chat",
        #             "ls_temperature": None,
        #         },
        #     ),
        # }
        msg = chunk["data"][0]
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：chunk["data"][0] 结构
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # stream_mode="messages" 时，chunk 的结构是：
        #   chunk = {"data": [message1, message2, ...], "metadata": {...}}
        # chunk["data"] 是一个消息列表（通常只有 1 条消息）
        # chunk["data"][0] 是最新消息对象
        # chunk["data"][0].content 是文本内容
        # 如果是 stream_mode="updates"，chunk["data"]
        # 则是字典，键是节点名，值是该节点的输出。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        if msg.content:
            print(msg.content, end="", flush=True)

    print("\n\n--- 流式输出结束 ---")

if __name__ == "__main__":
    example_4()
