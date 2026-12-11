"""
Lesson 08 - 示例 6：Store 持久化演示（SqliteStore）
源文件: lesson08_context_engineering.py (example_6)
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

def example_6():
    """
    示例 6：Store 持久化演示（SqliteStore）

    目标：演示真正的重启不丢失数据
    知识点：
      - SqliteStore 初始化
      - 数据持久化到硬盘
      - 重启后数据依然存在
    """
    print("\n===== 示例 6：Store 持久化演示（SqliteStore） =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # SqliteStore vs InMemoryStore
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # InMemoryStore:
    #   - 数据存在内存中
    #   - 进程结束，数据丢失
    #   - 适合开发和测试
    #
    # SqliteStore:
    #   - 数据存在本地硬盘文件（.db）
    #   - 进程重启，数据依然存在
    #   - 适合生产环境的长期存储
    #
    # 两者的 API 完全相同（put/get/search）,
    # 只需更换类名即可。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    from langgraph.store.sqlite import SqliteStore
    import sqlite3

    # 创建持久化 Store
    # SqliteStore 需要一个 sqlite3.Connection 对象
    db_path = "./lesson08_sqlite_store.db"
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # check_same_thread=False: 允许跨线程使用（LangGraph 使用线程池）
    # isolation_level=None: 禁用隐式事务，由 SqliteStore 自行管理
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    conn = sqlite3.connect(db_path, check_same_thread=False, isolation_level=None)
    store = SqliteStore(conn=conn)

    @dataclass
    class UserProfile:
        """用户配置上下文。"""

        user_id: str
        username: str

    @tool
    def save_profile(name: str, age: int, runtime: ToolRuntime[UserProfile]) -> str:
        """
        保存用户资料。

        参数:
            name: 用户姓名
            age: 用户年龄
        """
        user_id = runtime.context.user_id
        profile = {"name": name, "age": age, "saved_at": "2026-04-11"}
        # 存入 SqliteStore
        store.put(("profiles",), user_id, profile)
        return f"✅ 已保存 {name} 的资料（持久化到硬盘）"

    @tool
    def load_profile(runtime: ToolRuntime[UserProfile]) -> str:
        """获取用户资料。"""
        user_id = runtime.context.user_id
        profile = store.get(("profiles",), user_id)
        if profile:
            data = profile.value
            return f"用户 {data['name']}，年龄 {data['age']}，保存时间：{data['saved_at']}"
        return "暂无资料，请先保存。"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[save_profile, load_profile],
        system_prompt="你是一个用户资料管理助手。",
        context_schema=UserProfile,
        store=store,
    )

    print("\n--- 测试 1：保存资料（写入硬盘） ---")
    result1 = agent.invoke(
        {"messages": [("user", "保存我的资料：姓名张三，年龄 28")]},
        config={"callbacks": [langfuse_handler]},
        context=UserProfile(user_id="U001", username="张三"),
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：读取资料（从硬盘读取） ---")
    result2 = agent.invoke(
        {"messages": [("user", "我的资料是什么？")]},
        config={"callbacks": [langfuse_handler]},
        context=UserProfile(user_id="U001", username="张三"),
    )
    print(f"AI: {result2['messages'][-1].content}")

    print("\n--- 验证持久化 ---")
    print("✅ 数据已保存在 ./lesson08_sqlite_store.db")
    print("   即使重启代码，再次运行本示例，数据依然存在！")

if __name__ == "__main__":
    example_6()
