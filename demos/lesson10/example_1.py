"""
Lesson 10 - 示例 1：基础长期记忆 - 用户信息存储
源文件: lesson10_long_term_memory.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from langgraph.store.postgres import PostgresStore
import psycopg
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()
DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"

def get_postgres_store():
    """获取 PostgreSQL 存储实例（所有示例共用）。

    直接使用 psycopg.Connection + PostgresStore 构造函数。
    PostgresStore 内部会自动管理 JSONB 序列化。
    注意：PostgresStore 要求所有 value 必须为 dict 类型。
    """
    from psycopg_pool import ConnectionPool
    from psycopg.rows import dict_row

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

def example_1():
    """
    示例 1：基础长期记忆 - 用户信息存储

    目标：理解长期记忆的基本概念
    知识点：
      - Store 的持久化
      - 跨会话数据保留
      - 用户信息管理
    """
    print("\n===== 示例 1：基础长期记忆 - 用户信息存储 =====")

    # 创建持久化存储（生产环境使用 PostgresStore）
    store = get_postgres_store()

    @dataclass
    class UserContext:
        user_id: str

    @tool
    def save_profile(name: str, age: int, occupation: str, runtime: ToolRuntime[UserContext]) -> str:
        """
        保存用户个人信息。
        信息将长期保存，跨会话可用。

        参数:
            name: 姓名
            age: 年龄
            occupation: 职业
        """
        user_id = runtime.context.user_id
        profile = {"name": name, "age": age, "occupation": occupation}
        store.put(("profiles","datas"), user_id, profile)
        return f"✅ 个人信息已保存\n姓名: {name}\n年龄: {age}\n职业: {occupation}"

    @tool
    def get_profile(runtime: ToolRuntime[UserContext]) -> str:
        """获取保存的个人信息。"""
        user_id = runtime.context.user_id
        profile = store.get(("profiles", "datas"), user_id)

        if profile:
            p = profile.value
            return f"个人信息:\n- 姓名: {p['name']}\n- 年龄: {p['age']}\n- 职业: {p['occupation']}"
        return "暂无个人信息，请先保存资料"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[save_profile, get_profile],
        system_prompt="你是一个个人信息管理助手。",
        context_schema=UserContext,
        store=store,
    )

    print("\n--- 第一次会话：保存信息 ---")
    result1 = agent.invoke(
        {"messages": [("user", "我叫张三，28 岁，是一名程序员")]},
        config={"configurable": {"thread_id": "session_001"}, "callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001"),
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 第二次会话（新的 thread_id）：查询信息 ---")
    result2 = agent.invoke(
        {"messages": [("user", "我的个人信息是什么？")]},
        config={"configurable": {"thread_id": "session_002"}},  # 不同的会话
        context=UserContext(user_id="U001"),
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
