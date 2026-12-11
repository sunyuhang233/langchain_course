"""
Lesson 10 - 示例 2：Checkpointer + Store 组合使用
源文件: lesson10_long_term_memory.py (example_2)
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

def example_2():
    """
    示例 2：Checkpointer + Store 组合使用

    目标：展示短期记忆与长期记忆如何配合
    知识点：
      - Checkpointer 维持当前对话流（短期）
      - Store 保存用户长期画像（长期）
      - 两者同时传入 create_agent
    """
    print("\n===== 示例 2：Checkpointer + Store 组合使用 =====")

    store = get_postgres_store()

    # 创建 Checkpointer（短期记忆）
    from langgraph.checkpoint.postgres import PostgresSaver

    check_conn = psycopg.connect(DB_URI, autocommit=True, prepare_threshold=0)
    checkpointer = PostgresSaver(check_conn)
    checkpointer.setup()

    @dataclass
    class UserContext:
        user_id: str

    @tool
    def add_interest_tag(tag: str, runtime: ToolRuntime[UserContext]) -> str:
        """
        添加用户兴趣标签到 Store（长期记忆）。

        参数:
            tag: 兴趣标签
        """
        user_id = runtime.context.user_id
        data = store.get(("interests",), user_id)
        tags = data.value.get("tags", []) if data else []
        if tag not in tags:
            tags.append(tag)
        store.put(("interests",), user_id, {"tags": tags})
        return f"已添加兴趣标签: {tag}"

    @tool
    def get_user_persona(runtime: ToolRuntime[UserContext]) -> str:
        """从 Store 读取用户画像（长期记忆）。"""
        user_id = runtime.context.user_id
        interests = store.get(("interests",), user_id)
        tags = interests.value.get("tags", []) if interests else []

        persona = f"用户画像 (ID: {user_id}):\n"
        persona += f"兴趣标签: {', '.join(tags) if tags else '暂无'}\n"
        if "编程" in tags and "AI" in tags:
            persona += "分析: 技术型人才，对 AI 和编程感兴趣"
        elif "编程" in tags:
            persona += "分析: 编程爱好者"
        return persona

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[add_interest_tag, get_user_persona],
        system_prompt="你是一个用户画像分析助手。",
        context_schema=UserContext,
        store=store,
        checkpointer=checkpointer,  # 同时传入 checkpointer 和 store
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试 1：同一个 thread_id 内多轮对话
    # Checkpointer 让 AI 记得"刚才说了什么"
    # Store 让 AI 记得"长期兴趣是什么"
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 第 1 轮：添加第一个兴趣 ---")
    agent.invoke(
        {"messages": [("user", "我对编程感兴趣")]},
        config={"configurable": {"thread_id": "persona_001"}, "callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001"),
    )

    print("\n--- 第 2 轮：Checkpointer 记住上一轮（AI 知道刚才聊过编程） ---")
    agent.invoke(
        {"messages": [("user", "我还喜欢 AI")]},
        config={"configurable": {"thread_id": "persona_001"}, "callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001"),
    )

    print("\n--- 第 3 轮：读取画像（Store 提供了长期数据） ---")
    result = agent.invoke(
        {"messages": [("user", "生成我的用户画像")]},
        config={"configurable": {"thread_id": "persona_001"}, "callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001"),
    )
    print(f"AI: {result['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试 2：不同 thread_id，但同一个 user_id
    # Checkpointer 是空的（新会话），但 Store 数据还在
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 新会话：Checkpointer 重置，但 Store 数据仍在 ---")
    result2 = agent.invoke(
        {"messages": [("user", "生成我的用户画像")]},
        config={"configurable": {"thread_id": "persona_002"}, "callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001"),
    )
    print(f"AI: {result2['messages'][-1].content}")
    print("\n✅ 说明：新会话虽然不记得上次对话内容，但 Store 记住了你的长期兴趣！")

if __name__ == "__main__":
    example_2()
