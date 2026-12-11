"""
Lesson 08 - 示例 7：Store 持久化演示（PostgreSQL）
源文件: lesson08_context_engineering.py (example_7)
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

def example_7():
    """
    示例 7：Store 持久化演示（PostgreSQL）

    目标：演示使用生产级数据库作为 Store
    知识点：
      - PostgresStore 初始化
      - 生产环境配置
      - 与 SqliteStore 的对比
    """
    print("\n===== 示例 7：Store 持久化演示（PostgreSQL） =====")

    # 注意事项：
    # 1. PostgresStore 已内置在 langgraph 包中（无需额外安装包）
    # 2. 只需要安装: pip install psycopg psycopg-pool
    # 3. 需要本地或远程 PostgreSQL 数据库
    #        docker run -d \
    #   --name langgraph-pg \
    #   -e POSTGRES_USER=xiaoming \
    #   -e POSTGRES_PASSWORD=123123 \
    #   -e POSTGRES_DB=ai_memory \
    #   -p 5433:5432 \
    #   postgres

    from langgraph.store.postgres import PostgresStore

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # PostgresStore vs SqliteStore
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # SqliteStore:
    #   - 单文件数据库，适合轻量级应用
    #   - 并发写入性能较弱
    #
    # PostgresStore:
    #   - 生产级关系型数据库
    #   - 支持高并发读写，支持分布式部署
    #   - 适合企业级 AI 应用
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 配置你的 PostgreSQL 连接字符串
    # 注意：端口 5433 映射到容器内的 5432
    # 用户名/密码/数据库名需与 docker run 时的 -e 参数一致
    DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"

    try:
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 1. 创建连接对象 (必须使用 psycopg.connect)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # autocommit=True: 允许 setup() 执行 CREATE INDEX CONCURRENTLY
        # （该语句不能在事务块内运行）
        import psycopg

        conn = psycopg.connect(DB_URI, autocommit=True)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 2. 初始化 Store
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        store = PostgresStore(conn=conn)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 3. 初始化表结构（首次运行必须调用）
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # setup() 会创建 store 表（prefix, key, value 等字段）
        # 如果表已存在，setup() 不会重复创建（幂等操作）
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        store.setup()

        @dataclass
        class UserProfile:
            user_id: str
            username: str

        @tool
        def save_profile_pg(name: str, runtime: ToolRuntime[UserProfile]) -> str:
            """
            保存用户资料到 PostgreSQL。

            参数:
                name: 用户姓名
            """
            user_id = runtime.context.user_id
            store.put(("profiles",), user_id, {"name": name})
            return f"✅ 已将 {name} 存入 PostgreSQL"

        @tool
        def load_profile_pg(runtime: ToolRuntime[UserProfile]) -> str:
            """
            从 PostgreSQL 读取用户资料。
            """
            user_id = runtime.context.user_id
            profile = store.get(("profiles",), user_id)
            if profile:
                return f"用户: {profile.value['name']}"
            return "暂无记录"

        model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

        agent = create_agent(
            model=model,
            tools=[save_profile_pg, load_profile_pg],
            system_prompt="你是一个使用 PostgreSQL 作为记忆存储的助手。",
            context_schema=UserProfile,
            store=store,
        )

        print("\n--- 测试：写入并读取 ---")
        result = agent.invoke(
            {"messages": [("user", "保存我叫王五，然后读取我的名字")]},
            config={"callbacks": [langfuse_handler]},
            context=UserProfile(user_id="U002", username="王五"),
        )
        print(f"AI: {result['messages'][-1].content}")
        print("\n✅ 数据已持久化到 PostgreSQL 数据库！")

    except Exception as e:
        print(f"❌ 连接数据库失败: {e}")
        print("   请检查数据库连接设置及依赖安装情况。")

if __name__ == "__main__":
    example_7()
