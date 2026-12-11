"""
Lesson 09 - 示例 6：持久化短期记忆（PostgresSaver）
源文件: lesson09_short_term_memory.py (example_6)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_6():
    """
    示例 6：持久化短期记忆（PostgresSaver）

    目标：演示生产级 Checkpointer——进程重启后对话记忆不丢失
    知识点：
      - PostgresSaver 初始化与 setup()
      - 与 InMemorySaver 的对比
      - thread_id 隔离 + 持久化
      - 生产环境配置
    """
    print("\n===== 示例 6：持久化短期记忆（PostgresSaver） =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 为什么需要 PostgresSaver？
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # InMemorySaver 的问题：
    #   - 数据在进程内存中，进程结束全部丢失
    #   - 无法跨部署、跨进程恢复对话
    #   - 只适合开发和测试
    #
    # PostgresSaver 的优势：
    #   - 数据持久化到 PostgreSQL，进程重启不丢失
    #   - 支持多进程/多实例共享状态
    #   - 适合生产环境的长期运行
    #
    # 但语义上它依然是"短期记忆"（Checkpointer）：
    #   - 按 thread_id 隔离不同会话
    #   - 存的是对话过程，不是用户画像
    #   - Agent 不会跨 thread_id "认识"用户
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    from langgraph.checkpoint.postgres import PostgresSaver
    from psycopg_pool import ConnectionPool
    from psycopg.rows import dict_row

    DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"

    try:
        # 直接连接（单线程、开发测试够用）
        # conn = psycopg.connect(DB_URI, autocommit=True)
        # 1. 创建连接池（生产环境推荐）
        # 如果是本地单线程测试，也可以直接用 psycopg.connect() 替代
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

        # 2. 初始化 PostgresSaver
        checkpointer = PostgresSaver(pool)
        checkpointer.setup()  # 首次运行必须调用，创建 checkpoint 表结构

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # setup() 做了什么？
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 在 PostgreSQL 中创建 checkpoint 相关表：
        #   - checkpoints：存储每个 thread 的检查点
        #   - checkpoint_writes：存储待写入的更新
        #   - checkpoint_blobs：存储大对象
        # 表已存在时不会重复创建（幂等操作）
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.5)

        agent = create_agent(
            model=model,
            system_prompt="你是一个聊天助手，记住我们聊过的内容。",
            checkpointer=checkpointer,
        )

        print("\n--- 第 1 轮：自我介绍（写入 PostgreSQL） ---")
        result1 = agent.invoke(
            {"messages": [("user", "我叫张三，今年 28 岁，喜欢编程")]},
            config={"configurable": {"thread_id": "pg_chat_001"}, "callbacks": [langfuse_handler]},
        )
        print(f"AI: {result1['messages'][-1].content}")

        print("\n--- 第 2 轮：测试记忆（从 PostgreSQL 读取） ---")
        result2 = agent.invoke(
            {"messages": [("user", "你还记得我叫什么、喜欢什么吗？")]},
            config={"configurable": {"thread_id": "pg_chat_001"}, "callbacks": [langfuse_handler]},
        )
        print(f"AI: {result2['messages'][-1].content}")

        print("\n✅ 对话状态已持久化到 PostgreSQL")
        print("   即使关闭脚本、重启机器，再次运行本示例")
        print("   用相同的 thread_id 调用，Agent 依然记得之前的对话！")

    except Exception as e:
        print(f"❌ 连接数据库失败: {e}")
        print("   请确保 PostgreSQL 正在运行：")
        print(
            "   docker run -d --name langgraph-pg -e POSTGRES_USER=xiaoming "
            "-e POSTGRES_PASSWORD=123123 -e POSTGRES_DB=ai_memory -p 5433:5432 postgres"
        )

if __name__ == "__main__":
    example_6()
