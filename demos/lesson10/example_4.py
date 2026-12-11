"""
Lesson 10 - 示例 4：Profile vs Collection 模式
源文件: lesson10_long_term_memory.py (example_4)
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

def example_4():
    """
    示例 4：Profile vs Collection 模式

    目标：理解两种存储模式的区别
    知识点：
      - Profile：单用户单一档案
      - Collection：多条目集合
    """
    print("\n===== 示例 4：Profile vs Collection 模式 =====")

    store = get_postgres_store()

    @dataclass
    class UserContext:
        user_id: str

    @tool
    def set_user_preference(key: str, value: str, runtime: ToolRuntime[UserContext]) -> str:
        """
        设置用户偏好（Profile 模式）。
        每个用户只有一个配置。
        """
        user_id = runtime.context.user_id
        data = store.get(("prefs",), user_id)
        prefs = data.value if data else {}
        prefs[key] = value
        store.put(("prefs",), user_id, prefs)
        return f"已保存: {key} = {value}"

    @tool
    def add_bookmark(url: str, title: str, runtime: ToolRuntime[UserContext]) -> str:
        """
        添加书签（Collection 模式）。
        用户可以有多个书签。
        """
        user_id = runtime.context.user_id
        bookmarks = store.search(("bookmarks", user_id))
        bookmark_id = len(bookmarks) + 1
        store.put(("bookmarks", user_id), f"bm_{bookmark_id}", {"url": url, "title": title})
        return f"已添加书签: {title} ({url})"

    @tool
    def list_bookmarks(runtime: ToolRuntime[UserContext]) -> str:
        """列出所有书签。"""
        user_id = runtime.context.user_id
        bookmarks = store.search(("bookmarks", user_id))

        if not bookmarks:
            return "暂无书签"

        output = "书签列表:\n"
        for bm in bookmarks:
            output += f"- {bm.value['title']}: {bm.value['url']}\n"

        return output

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[set_user_preference, add_bookmark, list_bookmarks],
        system_prompt="你是一个个人助手，管理用户的偏好和书签。",
        context_schema=UserContext,
        store=store,
    )

    print("\n--- 测试 1：Profile 模式 ---")
    result1 = agent.invoke(
        {"messages": [("user", "把我的主题设置为暗色")]},
        config={"configurable": {"thread_id": "profile_demo"}, "callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001"),
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：Collection 模式 ---")
    result2 = agent.invoke(
        {"messages": [("user", "添加一个书签：GitHub，网址 github.com")]},
        config={"configurable": {"thread_id": "profile_demo"}},
        context=UserContext(user_id="U001"),
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
