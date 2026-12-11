"""
Lesson 07 - 示例 3：数据分析 Agent
源文件: lesson07_sql_agent.py (example_3)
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

def example_3():
    """
    示例 3：数据分析 Agent

    目标：创建能进行数据分析的 SQL Agent
    知识点：
      - SQL 聚合查询（COUNT, SUM, AVG, GROUP BY）
      - 多表 JOIN 查询
      - 统计分析
    """
    print("\n===== 示例 3：数据分析 Agent =====")

    # 1. 初始化数据库
    _create_sample_db()
    db = SQLDatabase.from_uri("sqlite:///./lesson07_sample.db")

    @tool
    def analyze_data(query_type: str) -> str:
        """
        执行数据分析查询。

        参数:
            query_type: 分析类型
                - "user_stats": 用户统计（平均薪资、最高薪资等）
                - "order_stats": 订单统计（总订单数、总金额等）
                - "user_orders": 用户订单分析（JOIN 查询）

        返回:
            分析结果
        """
        try:
            if query_type == "user_stats":
                sql = """
                    SELECT
                        COUNT(*) as 用户总数,
                        ROUND(AVG(salary), 0) as 平均薪资,
                        MAX(salary) as 最高薪资,
                        MIN(salary) as 最低薪资,
                        ROUND(AVG(age), 1) as 平均年龄
                    FROM users
                """
                result = db.run(sql)
                return f"📊 用户统计分析:\n{result}"

            elif query_type == "order_stats":
                sql = """
                    SELECT
                        COUNT(*) as 订单总数,
                        SUM(amount) as 订单总金额,
                        ROUND(AVG(amount), 0) as 平均订单金额,
                        MAX(amount) as 最高订单金额
                    FROM orders
                """
                result = db.run(sql)
                return f"📊 订单统计分析:\n{result}"

            elif query_type == "user_orders":
                sql = """
                    SELECT
                        u.name as 用户姓名,
                        COUNT(o.order_id) as 订单数,
                        SUM(o.amount) as 消费总额
                    FROM users u
                    LEFT JOIN orders o ON u.id = o.user_id
                    GROUP BY u.name
                    ORDER BY 消费总额 DESC
                """
                result = db.run(sql)
                return f"📊 用户订单分析:\n{result}"

            else:
                return f"❌ 未知的分析类型: {query_type}"

        except Exception as e:
            return f"❌ 查询执行失败: {str(e)}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[analyze_data],
        system_prompt="""你是一个数据分析专家，擅长：
- 用户数据分析
- 订单数据统计
- 用户消费行为分析

请根据数据给出专业的分析和建议。""",
    )

    print("\n--- 测试 1：用户统计 ---")
    result1 = agent.invoke(
        {"messages": [("user", "帮我统计一下用户的基本数据")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：用户消费分析 ---")
    result2 = agent.invoke(
        {"messages": [("user", "分析一下用户的订单和消费情况")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
