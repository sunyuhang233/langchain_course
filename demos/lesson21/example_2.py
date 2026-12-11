"""
Lesson 21 - 示例 2：StoreBackend 持久化存储
源文件: lesson21_deepagents_backends.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
import os
import json
import asyncio
from datetime import timedelta
from typing import Optional
from deepagents import create_deep_agent
from deepagents.backends import (
    StateBackend,
    FilesystemBackend,
    LocalShellBackend,
    StoreBackend,
    CompositeBackend,
)
from langgraph.store.memory import InMemoryStore
load_dotenv()
langfuse_handler = CallbackHandler()

def get_postgres_store():
    """获取 PostgreSQL 存储实例（所有示例共用）。

    直接使用 psycopg.Connection + PostgresStore 构造函数。
    PostgresStore 内部会自动管理 JSONB 序列化。
    注意：PostgresStore 要求所有 value 必须为 dict 类型。
    """
    from psycopg_pool import ConnectionPool
    from psycopg.rows import dict_row
    from langgraph.store.postgres import PostgresStore

    DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"
    connection_kwargs = {
        "autocommit": True,  # 【必须】关闭隐式事务。因为 setup() 需要执行 CREATE INDEX CONCURRENTLY，该命令不能在事务块内运行
        "prepare_threshold": 0,  # 【推荐】关闭预编译语句。防止连接池在多进程/重启后出现 "Cached plan must not change result type" 报错
        "row_factory": dict_row,  # 【推荐】将查询结果转为字典格式（如 {"thread_id": "xxx"}），方便 LangGraph 底层按字段名读取
    }
    pool = ConnectionPool(
        conninfo=DB_URI,
        max_size=5,  # 连接池最大连接数。限制并发请求数量，保护数据库连接资源
        kwargs=connection_kwargs,
    )

    store = PostgresStore(pool)
    store.setup()  # 自动创建/迁移 store 表
    return store

def example_2():
    """
    示例 2：StoreBackend 持久化存储
    """
    print("\n===== 示例 2：StoreBackend 持久化存储 =====")
    from deepagents.backends import StoreBackend  # 直接从 backends 导入
    from langchain.tools import tool
    from dataclasses import dataclass

    @dataclass
    class UserContext:
        """用户上下文。"""

        user_id: str
        user_level: str  # "new", "regular", "vip"

    @tool
    def store_data(namespace: str, key: str, value_str: str) -> str:
        """存储数据到 Store。"""
        try:
            value = json.loads(value_str)
        except:
            value = {"raw": value_str}
        store.put((namespace,), key, value)
        print(f"已存储：{namespace}/{key}")
        return f"已存储：{namespace}/{key}"

    @tool
    def get_data(namespace: str, key: str) -> str:
        """从 Store 获取数据。"""
        data = store.get((namespace,), key)
        if not data:
            return f"未找到：{namespace}/{key}"
        return f"{namespace}/{key} = {json.dumps(data.value, ensure_ascii=False)}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # store = InMemoryStore()
    store = get_postgres_store()
    agent = create_deep_agent(
        model=model,
        # tools=[store_data, get_data],
        system_prompt="""你是一个测试助手。""",
        backend=StoreBackend(store=store, namespace=lambda rt: (rt.context.user_id,)),
        context_schema=UserContext,
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # StoreBackend 参数详解
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 参数：
    #   runtime: Any (默认：None)
    #     运行时上下文，由框架自动注入。
    #
    #   store: BaseStore | None (默认：None)
    #     LangGraph Store 实例。
    #     - InMemoryStore: 内存存储，重启丢失
    #     - PostgresStore: PostgreSQL 持久化（生产推荐）
    #     - RedisStore: Redis 存储（高速缓存）
    #
    #   namespace: Callable[[Runtime], tuple[str, ...]] | None (默认：None)
    #     命名空间工厂函数，用于数据隔离。
    #     - lambda rt: (rt.server_info.user.identity,): 按用户隔离
    #     - lambda rt: ("org", rt.org_id): 按组织隔离
    #
    #   file_format: Literal['v1', 'v2'] (默认：'v2')
    #     文件格式版本，推荐使用 v2。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    config = {"configurable": {"thread_id": "state-backend-001"}, "callbacks": [langfuse_handler]}

    print("\n--- 测试：存储和检索数据 ---")
    result = agent.invoke(
        {"messages": [("user", "存储数据：键 U001，值 {'name': '张三', 'role': 'engineer'}")]},
        config=config,
        context=UserContext(user_id="uid001", user_level="vip"),
    )

    print(f"AI: {result['messages'][-1].content}")

    print("\n--- 测试 2：列出目录内容 ---")
    result = agent.invoke(
        {"messages": [("user", "获取数据：键 U001")]},
        config=config,
        context=UserContext(user_id="uid001", user_level="vip"),
    )
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
