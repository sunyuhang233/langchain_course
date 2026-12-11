"""
Lesson 14 - 示例 3：错误处理与容错
源文件: lesson14_langgraph_practice.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
import os
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：错误处理与容错

    难度：⭐⭐⭐ 进阶篇
    目标：掌握 LangGraph 中的错误处理最佳实践
    知识点：
      - 工具内部错误处理
      - Agent 级别错误恢复
      - 降级策略
    """
    print("\n===== 示例 3：错误处理与容错 =====")

    from langchain.agents import create_agent
    from langchain.tools import tool
    import random

    @tool
    def fetch_external_api(endpoint: str) -> str:
        """调用外部 API 获取数据（可能失败）。"""
        api_responses = {
            "weather": {"city": "北京", "temperature": 25, "condition": "晴朗"},
            "news": {"headlines": ["AI 技术突破", "科技新闻摘要"]},
            "stock": {"symbol": "AAPL", "price": 178.5, "change": "+1.2%"},
        }
        r = random.random()
        print(r)
        if r < 0.3:
            return f"外部 API 暂时不可用。Endpoint: {endpoint}"
        data = api_responses.get(endpoint)
        if not data:
            return f"未找到端点 '{endpoint}' 的数据。"
        import json

        return json.dumps(data, ensure_ascii=False, indent=2)

    @tool
    def fallback_cache(endpoint: str) -> str:
        """从本地缓存获取数据（降级方案）。"""
        cache_db = {
            "weather": {"city": "北京", "temperature": 24, "condition": "多云（缓存）"},
            "news": {"headlines": ["昨日新闻摘要"]},
            "stock": {"symbol": "AAPL", "price": 177.8, "change": "+0.8%（缓存）"},
        }
        data = cache_db.get(endpoint)
        if data:
            import json

            return f"[来自缓存] {json.dumps(data, ensure_ascii=False, indent=2)}"
        return f"缓存中无 '{endpoint}' 数据"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建带错误处理的 Agent
    error_handling_agent = create_agent(
        model=model,
        tools=[fetch_external_api, fallback_cache],
        checkpointer=InMemorySaver(),
        system_prompt="""你是一个具备容错能力的数据助手。
错误处理策略：
1. 先尝试调用外部 API
2. 如果 API 失败，自动切换到缓存
请按照这个策略帮助用户获取数据。""",
    )

    # 测试
    print("\n--- 测试：获取天气数据 ---")
    config = {"configurable": {"thread_id": "error-session-001"}, "callbacks": [langfuse_handler]}

    result = error_handling_agent.invoke(
        {"messages": [("user", "帮我获取天气数据")]},
        config=config,
    )
    print(f"用户：帮我获取天气数据")
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
