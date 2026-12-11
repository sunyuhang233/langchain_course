"""
Lesson 07 - 示例 1：真实 SQLDatabase 与基础查询
源文件: lesson07_sql_agent.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
from langchain_core.messages import AIMessage
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv
import os
import sqlite3
load_dotenv()
langfuse_handler = CallbackHandler()

def _create_sample_db(db_path: str = "./lesson07_sample.db"):
    """创建示例 SQLite 数据库。"""
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()  # 用于执行 SQL 命令并获取结果的指针

    # 创建用户表
    cursor.execute(
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER,
            city TEXT,
            salary REAL
        )
    """
    )

    # 创建订单表
    cursor.execute(
        """
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            user_id INTEGER,
            product TEXT,
            amount REAL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """
    )

    # 插入测试数据
    users = [
        (1, "张三", 28, "北京", 15000),
        (2, "李四", 32, "上海", 20000),
        (3, "王五", 25, "广州", 12000),
        (4, "赵六", 35, "深圳", 25000),
        (5, "钱七", 30, "北京", 18000),
    ]
    # execute：一条一条地执行 SQL（效率低）。
    # executemany：一次性批量执行多条结构相同的 SQL（效率高）。
    cursor.executemany("INSERT INTO users VALUES (?, ?, ?, ?, ?)", users)

    orders = [
        (1001, 1, "iPhone", 5999),
        (1002, 2, "MacBook", 12999),
        (1003, 1, "AirPods", 1999),
        (1004, 3, "iPad", 4799),
        (1005, 4, "MacBook Pro", 18999),
    ]
    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders)

    conn.commit()
    conn.close()
    print(f"✅ 示例数据库已创建: {db_path}")

def example_1():
    """
    示例 1：真实 SQLDatabase 与基础查询

    目标：理解 LangChain SQLDatabase 组件
    知识点：
      - SQLDatabase 初始化
      - table_info 查看表结构
      - 安全执行 SQL 查询
    """
    print("\n===== 示例 1：真实 SQLDatabase 与基础查询 =====")

    # 1. 创建示例数据库
    _create_sample_db()

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # SQLDatabase 组件详解
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # SQLDatabase 是 LangChain 提供的数据库抽象层。
    # 它封装了 SQLAlchemy 引擎，提供安全的 SQL 交互接口。
    #
    # 支持的数据库（任何 SQLAlchemy 兼容的数据库）：
    #   - SQLite:    "sqlite:///./example.db"
    #   - PostgreSQL: "postgresql://user:pass@localhost/dbname"
    #   - MySQL:     "mysql://user:pass@localhost/dbname"
    #   - Oracle:    "oracle://user:pass@localhost/dbname"
    #
    # 核心功能：
    #   1. get_table_names(): 列出所有表
    #   2. get_table_info(): 查看表结构（DDL 语句）
    #   3. run(sql): 执行 SQL 查询并返回结果
    #   4. get_context(): 获取数据库上下文信息（用于 Agent）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 2. 初始化 SQLDatabase
    db = SQLDatabase.from_uri("sqlite:///./lesson07_sample.db")

    # 3. 查看数据库结构
    print("\n--- 数据库结构信息 ---")
    print(f"可用表: {db.get_table_names()}")
    print(f"\n表结构 (table_info):\n{db.table_info}")

    # 4. 测试直接查询
    print("\n--- 测试直接查询 ---")
    result = db.run("SELECT * FROM users LIMIT 2")
    print(f"查询结果:\n{result}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 5. 使用 SQLDatabaseToolkit 创建 Agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # SQLDatabaseToolkit 是 LangChain 提供的 SQL 工具包。
    # 它会自动生成多个工具供 Agent 使用：
    #
    #   - sql_db_query:        执行 SQL 查询
    #   - sql_db_schema:       查询表结构
    #   - sql_db_list_tables:  列出所有表
    #   - sql_db_query_checker: 检查 SQL 语法
    #
    # Agent 会自动决定使用哪个工具：
    #   1. 先列出可用表 (sql_db_list_tables)
    #   2. 查看表结构 (sql_db_schema)
    #   3. 生成并执行 SQL (sql_db_query)
    #   4. 如有错误，检查语法并重试 (sql_db_query_checker)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    # 创建 SQL 工具包
    toolkit = SQLDatabaseToolkit(db=db, llm=model)
    tools = toolkit.get_tools()

    print(f"\n--- Toolkit 提供的工具 ---")
    for t in tools:
        print(f"  - {t.name}: {t.description}")

    # 创建 SQL Agent
    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt="""你是一个数据库助手，帮助用户查询数据。
请使用提供的工具来探索数据库结构并执行查询。
如果查询失败，请分析错误原因并尝试修正。""",
    )

    print("\n--- 测试 1：查询所有用户 ---")
    result1 = agent.invoke(
        {"messages": [("user", "列出所有用户的姓名和城市")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：条件查询 ---")
    result2 = agent.invoke(
        {"messages": [("user", "查询薪资超过 15000 的用户")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
