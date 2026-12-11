"""
Lesson 07 - 示例 2：手动封装 SQL 工具与权限控制
源文件: lesson07_sql_agent.py (example_2)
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

def example_2():
    """
    示例 2：手动封装 SQL 工具与权限控制

    目标：掌握如何自定义 SQL 工具
    知识点：
      - 手动创建查询工具
      - SQL 注入防护
      - 只读访问控制
      - 查询结果格式化
    """
    print("\n===== 示例 2：手动封装 SQL 工具与权限控制 =====")

    # 1. 初始化数据库（确保数据库存在）
    _create_sample_db()
    db = SQLDatabase.from_uri("sqlite:///./lesson07_sample.db")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 为什么需要手动封装 SQL 工具？
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 虽然 SQLDatabaseToolkit 提供了开箱即用的工具，
    # 但在生产环境中，我们通常需要：
    #
    #   1. 限制查询类型：只允许 SELECT，禁止 INSERT/UPDATE/DELETE
    #   2. 限制访问表：只允许访问特定表
    #   3. 限制返回行数：防止全表扫描拖慢系统
    #   4. 自定义错误处理：友好的错误提示
    #   5. 查询日志：记录所有执行的 SQL
    #
    # 下面演示如何手动封装一个安全的 SQL 查询工具。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    @tool
    def safe_sql_query(sql: str) -> str:
        """
        安全执行 SQL 查询（只读模式）。

        参数:
            sql: SQL 查询语句

        返回:
            查询结果（最多返回 10 行）
        """
        # 安全检查 1：只允许 SELECT
        sql_stripped = sql.strip().upper()
        if not sql_stripped.startswith("SELECT"):
            return "❌ 错误：只允许执行 SELECT 查询"

        # 安全检查 2：阻止危险关键字
        dangerous = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "TRUNCATE"]
        for keyword in dangerous:
            if keyword in sql_stripped:
                return f"❌ 错误：禁止使用 {keyword} 操作"

        try:
            # 安全检查 3：限制返回行数（自动追加 LIMIT）
            if "LIMIT" not in sql.upper():
                sql = sql.rstrip(";") + " LIMIT 10"

            # 执行查询
            result = db.run(sql)
            if not result or result.strip() == "":
                return "查询结果为空"
            return f"✅ 查询成功:\n{result}"

        except Exception as e:
            return f"❌ 查询执行失败: {str(e)}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[safe_sql_query],
        system_prompt="""你是一个数据库助手，帮助用户安全地查询数据。
- 将 SQL 结果格式化为易读的格式
- 如果查询失败，解释错误原因""",
    )

    print("\n--- 测试 1：正常查询 ---")
    result1 = agent.invoke(
        {"messages": [("user", "查询 users 表中所有用户的姓名和薪资")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：尝试危险操作（应被拦截）---")
    result2 = agent.invoke(
        {"messages": [("user", "DELETE FROM users WHERE id = 1")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
