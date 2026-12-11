"""
Lesson 08 - 示例 5：综合实战 - 个性化推荐系统
源文件: lesson08_context_engineering.py (example_5)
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

def example_5():
    """
    示例 5：综合实战 - 个性化推荐系统

    目标：综合运用所有上下文概念
    知识点：
      - 多层上下文整合
      - 用户画像构建
      - 个性化推荐
      - 完整生产级实现
    """
    print("\n===== 示例 5：综合实战 - 个性化推荐系统 =====")

    @dataclass
    class UserContext:
        """用户上下文。"""

        user_id: str
        user_level: str  # "new", "regular", "vip"

    # 用户数据存储
    user_store = InMemoryStore()

    # 商品数据库
    products_db = [
        {"id": 1, "name": "Python 入门教程", "category": "编程", "price": 99, "level": "new"},
        {"id": 2, "name": "Python 进阶实战", "category": "编程", "price": 199, "level": "regular"},
        {"id": 3, "name": "AI 深度学习", "category": "AI", "price": 299, "level": "regular"},
        {"id": 4, "name": "VIP 专属课程", "category": "精品", "price": 599, "level": "vip"},
        {"id": 5, "name": "机器学习实战", "category": "AI", "price": 249, "level": "regular"},
    ]

    @tool
    def view_history(runtime: ToolRuntime[UserContext]) -> str:
        """获取用户浏览历史。"""
        user_id = runtime.context.user_id
        history = user_store.get(("history",), user_id)
        if history:
            return f"浏览历史: {', '.join(history.value)}"
        return "暂无浏览历史"

    @tool
    def record_view(product_name: str, runtime: ToolRuntime[UserContext]) -> str:
        """
        记录浏览记录。

        参数:
            product_name: 商品名称
        """
        user_id = runtime.context.user_id
        history = user_store.get(("history",), user_id)
        views = history.value if history else []
        views.append(product_name)
        user_store.put(("history",), user_id, views)
        return f"已记录浏览: {product_name}"

    @tool
    def get_recommendations(runtime: ToolRuntime[UserContext]) -> str:
        """根据用户等级和历史获取推荐。"""
        ctx = runtime.context
        user_id = ctx.user_id
        user_level = ctx.user_level

        # 获取历史
        history = user_store.get(("history",), user_id)
        viewed = history.value if history else []

        # 根据等级过滤
        level_products = [p for p in products_db if p["level"] == user_level]

        # 排除已浏览的
        recommended = [p for p in level_products if p["name"] not in viewed]

        if not recommended:
            return "暂无推荐商品"

        output = f"为您推荐 ({user_level} 专属):\n"
        for p in recommended[:3]:
            output += f"- {p['name']}: ¥{p['price']} ({p['category']})\n"

        return output

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[view_history, record_view, get_recommendations],
        system_prompt="""你是一个个性化商品推荐助手。
- 根据用户等级推荐商品
- 记录用户浏览历史
- 推荐未浏览过的商品""",
        context_schema=UserContext,
        store=user_store,
    )

    print("\n--- 测试 1：新用户体验 ---")
    result1 = agent.invoke(
        {"messages": [("user", "有什么推荐的？")]},
        config={"callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001", user_level="regular"),
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：浏览商品 ---")
    result2 = agent.invoke(
        {"messages": [("user", "我想看看 Python 进阶实战")]},
        config={"callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001", user_level="regular"),
    )
    print(f"AI: {result2['messages'][-1].content}")

    print("\n--- 测试 3：问浏览历史 ---")
    result2 = agent.invoke(
        {"messages": [("user", "我看过哪些")]},
        config={"callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001", user_level="regular"),
    )
    print(f"AI: {result2['messages'][-1].content}")

    print("\n--- 测试 4：再次推荐（排除已浏览）---")
    result3 = agent.invoke(
        {"messages": [("user", "还有什么其他推荐？")]},
        config={"callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001", user_level="regular"),
    )
    print(f"AI: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
