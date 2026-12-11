"""
Lesson 13 - 示例 3：事件流 - astream_events
源文件: lesson13_langgraph_streaming.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from dotenv import load_dotenv
import asyncio
load_dotenv()
langfuse_handler = CallbackHandler()
DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"

def example_3():
    """
    示例 3：事件流 - astream_events

    目标：掌握使用事件流监控 Agent 执行过程
    知识点：
      - astream_events() 方法
      - 不同类型的事件处理
      - 实时监控工具调用和模型输出
    """
    print("\n===== 示例 3：事件流 - astream_events =====")

    from langchain.agents import create_agent
    from langchain.tools import tool
    import asyncio

    @tool
    def analyze_data(metric: str, region: str) -> str:
        """
        分析指定地区的业务指标数据。

        参数:
            metric: 指标名称（如 revenue、orders、users）
            region: 地区名称

        返回:
            数据分析结果
        """
        data_db = {
            ("revenue", "华东"): {"value": 1500000, "growth": 15.5, "rank": 1},
            ("revenue", "华南"): {"value": 1200000, "growth": 12.3, "rank": 2},
            ("orders", "华东"): {"value": 3200, "growth": 18.2, "rank": 1},
            ("orders", "华南"): {"value": 2800, "growth": 14.5, "rank": 2},
            ("users", "华东"): {"value": 50000, "growth": 22.1, "rank": 1},
            ("users", "华南"): {"value": 42000, "growth": 19.8, "rank": 2},
        }
        key = (metric, region)
        data = data_db.get(key)
        if data:
            return f"{region}地区 {metric} 指标: 值={data['value']}, 增长率={data['growth']}%, 排名=第{data['rank']}名"
        return f"暂无法查询 {region} 地区的 {metric} 指标数据"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建数据分析 Agent
    agent = create_agent(
        model=model,
        tools=[analyze_data],
        system_prompt="你是一个数据分析助手，帮助用户分析业务指标。",
    )

    # 使用 asyncio.run 运行异步事件流
    async def run_event_stream():
        """运行事件流监控"""
        print("\n--- 事件流监控开始 ---")
        print("用户: 分析一下华东地区的 revenue 指标")
        print("\n[事件流输出]")
        print("-" * 50)

        # 使用 astream_events 监控执行过程
        first_event = True  # 标记是否是第一个 event
        async for event in agent.astream_events(
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # 代码解释：astream_events() 异步方法
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # astream_events() 是 LangGraph/LangChain 提供的异步事件流方法。
            #
            # 与 stream() 的对比：
            #   stream()        → 同步方法，输出图状态变化
            #   astream_events() → 异步方法，输出底层执行事件
            #
            # astream_events() 能捕获更细粒度的事件：
            #   - 模型开始/结束/流式输出
            #   - 工具开始/结束
            #   - 链开始/结束
            #   - 等等...
            #
            # 必须使用 async for 遍历，需要 async/await 环境。
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            {"messages": [("user", "帮我分析一下华东地区的 revenue 指标")]},
            version="v2",
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # 代码解释：version="v2" 参数
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # astream_events() 的 version 参数指定事件格式的版本。
            #
            #   "v1" → 旧版事件格式（已废弃）
            #   "v2" → 新版事件格式（推荐使用）
            #
            # v2 版本的事件结构更一致、更清晰：
            #   {
            #     "event": "on_chat_model_stream",
            #     "name": "ChatModel",
            #     "data": {"chunk": ...},
            #     "metadata": {...}
            #   }
            #
            # 始终使用 version="v2"，除非有兼容旧代码的需求。
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            config={"callbacks": [langfuse_handler]},
        ):
            if first_event:
                print(f"\n完整内容: {event}")
                first_event = False

            event_type = event.get("event", "")
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # 代码解释：事件类型字符串
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # event_type 是事件的核心标识，常见类型包括：
            #
            #   "on_chain_start"     → 链（节点）开始执行
            #   "on_chain_end"       → 链（节点）执行完成
            #   "on_chain_error"     → 链执行出错
            #
            #   "on_chat_model_start" → 模型开始生成
            #   "on_chat_model_stream" → 模型流式输出中
            #   "on_chat_model_end"    → 模型生成完成
            #
            #   "on_tool_start"   → 工具开始执行
            #   "on_tool_end"     → 工具执行完成
            #   "on_tool_error"   → 工具执行出错
            #
            #   "on_retriever_start" → 检索器开始
            #   "on_retriever_end"   → 检索器完成
            #
            # 通过监听这些事件，可以实时了解 Agent 的执行进度。
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            event_name = event.get("name", "")
            event_data = event.get("data", {})

            # 处理不同事件类型
            if event_type == "on_chain_start":
                print(f"[开始] 节点: {event_name}")

            elif event_type == "on_chain_end":
                print(f"[完成] 节点: {event_name}")

            elif event_type == "on_chat_model_start":
                print(f"[模型] 开始生成回复...")

            elif event_type == "on_chat_model_stream":
                # 获取流式文本
                chunk = event_data.get("chunk", {})
                if hasattr(chunk, "content") and chunk.content:
                    print(chunk.content, end="", flush=True)

            elif event_type == "on_tool_start":
                tool_input = event_data.get("input", {})
                print(f"\n[工具] 调用: {event_name}, 参数: {tool_input}")

            elif event_type == "on_tool_end":
                tool_output = event_data.get("output", {})
                if hasattr(tool_output, "content"):
                    print(f"[工具] 输出: {tool_output.content[:100]}...")

        print("\n" + "-" * 50)
        print("--- 事件流监控结束 ---")

    # 运行异步事件流
    asyncio.run(run_event_stream())

if __name__ == "__main__":
    example_3()
