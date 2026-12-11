"""
Lesson 07 - 示例 4：多数据源整合 - BI Agent
源文件: lesson07_sql_agent.py (example_4)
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

def example_4():
    """
    示例 4：多数据源整合 - BI Agent

    目标：创建多数据库整合的商业智能 Agent
    知识点：
      - 多个 SQLDatabase 实例
      - 跨库查询
      - 业务指标计算
    """
    print("\n===== 示例 4：多数据源整合 - BI Agent =====")

    # 创建销售数据库
    sales_db_path = "./lesson07_sales.db"
    if os.path.exists(sales_db_path):
        os.remove(sales_db_path)

    conn = sqlite3.connect(sales_db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE sales (
            id INTEGER PRIMARY KEY,
            region TEXT,
            product TEXT,
            revenue REAL,
            month TEXT
        )
    """
    )
    cursor.executemany(
        "INSERT INTO sales VALUES (?, ?, ?, ?, ?)",
        [
            (1, "华东", "产品A", 50000, "1月"),
            (2, "华东", "产品B", 40000, "1月"),
            (3, "华南", "产品A", 35000, "1月"),
            (4, "华南", "产品C", 30000, "1月"),
            (5, "华北", "产品B", 45000, "1月"),
            (6, "华北", "产品A", 55000, "2月"),
            (7, "华东", "产品C", 25000, "2月"),
        ],
    )
    conn.commit()
    conn.close()

    # 初始化销售数据库
    sales_db = SQLDatabase.from_uri(f"sqlite:///{sales_db_path}")

    # 创建客户数据库
    customer_db_path = "./lesson07_customers.db"
    if os.path.exists(customer_db_path):
        os.remove(customer_db_path)

    conn = sqlite3.connect(customer_db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT,
            region TEXT,
            tier TEXT
        )
    """
    )
    cursor.executemany(
        "INSERT INTO customers VALUES (?, ?, ?, ?)",
        [
            (1, "客户A", "华东", "VIP"),
            (2, "客户B", "华南", "普通"),
            (3, "客户C", "华北", "VIP"),
            (4, "客户D", "华东", "普通"),
        ],
    )
    conn.commit()
    conn.close()

    # 初始化客户数据库
    customer_db = SQLDatabase.from_uri(f"sqlite:///{customer_db_path}")

    @tool
    def query_sales(sql: str) -> str:
        """查询销售数据库。只允许 SELECT。"""
        if not sql.strip().upper().startswith("SELECT"):
            return "❌ 错误：只允许 SELECT 查询"
        try:
            return f"销售数据:\n{sales_db.run(sql)}"
        except Exception as e:
            return f"❌ 查询失败: {str(e)}"

    @tool
    def query_customers(sql: str) -> str:
        """查询客户数据库。只允许 SELECT。"""
        if not sql.strip().upper().startswith("SELECT"):
            return "❌ 错误：只允许 SELECT 查询"
        try:
            return f"客户数据:\n{customer_db.run(sql)}"
        except Exception as e:
            return f"❌ 查询失败: {str(e)}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[query_sales, query_customers],
        system_prompt="""你是一个商业智能分析助手。
你有两个数据源：
  1. 销售数据库（sales 表：region, product, revenue, month）
  2. 客户数据库（customers 表：name, region, tier）

请使用 query_sales 或 query_customers 工具来查询数据并回答用户问题。""",
    )

    print("\n--- 测试 1：销售分析 ---")
    result1 = agent.invoke(
        {"messages": [("user", "各区域的销售额分别是多少？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：客户分析 ---")
    result2 = agent.invoke(
        {"messages": [("user", "有多少个 VIP 客户？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
