"""
Lesson 14 - 示例 1：自定义 SQL Agent
源文件: lesson14_langgraph_practice.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
import os
load_dotenv()
langfuse_handler = CallbackHandler()

def example_1():
    """
    示例 1：自定义 SQL Agent

    难度：⭐ 基础篇
    目标：构建能执行 SQL 查询的数据分析 Agent
    知识点：
      - SQL 执行工具
      - 表结构查询
      - 安全限制（只读查询）
    """
    print("\n===== 示例 1：自定义 SQL Agent =====")

    from langchain.agents import create_agent
    from langchain.tools import tool
    import json

    # 模拟数据库表结构
    database_schema = {
        "users": {
            "columns": {
                "user_id": "INT PRIMARY KEY",
                "name": "VARCHAR(50)",
                "email": "VARCHAR(100)",
                "city": "VARCHAR(50)",
                "level": "VARCHAR(20)",
            },
            "data": [
                {"user_id": 1, "name": "张三", "email": "zhangsan@example.com", "city": "北京", "level": "VIP"},
                {"user_id": 2, "name": "李四", "email": "lisi@example.com", "city": "上海", "level": "普通会员"},
                {"user_id": 3, "name": "王五", "email": "wangwu@example.com", "city": "深圳", "level": "黄金会员"},
            ],
        },
        "orders": {
            "columns": {
                "order_id": "INT PRIMARY KEY",
                "user_id": "INT",
                "product": "VARCHAR(100)",
                "amount": "DECIMAL(10,2)",
                "order_date": "DATE",
                "status": "VARCHAR(20)",
            },
            "data": [
                {
                    "order_id": 1001,
                    "user_id": 1,
                    "product": "iPhone 15",
                    "amount": 7999,
                    "order_date": "2024-01-10",
                    "status": "已完成",
                },
                {
                    "order_id": 1002,
                    "user_id": 1,
                    "product": "AirPods Pro",
                    "amount": 1999,
                    "order_date": "2024-02-15",
                    "status": "已完成",
                },
                {
                    "order_id": 1003,
                    "user_id": 2,
                    "product": "iPad Air",
                    "amount": 4999,
                    "order_date": "2024-01-20",
                    "status": "已完成",
                },
            ],
        },
    }

    @tool
    def get_table_schema(table_name: str) -> str:
        """查询数据库表的结构信息。"""
        table = database_schema.get(table_name)
        if not table:
            return f"表 '{table_name}' 不存在。可用的表有：{', '.join(database_schema.keys())}"
        columns_info = "\n".join(f"  - {col}: {dtype}" for col, dtype in table["columns"].items())
        return f"表 '{table_name}' 的结构:\n{columns_info}"

    @tool
    def execute_sql_query(sql: str) -> str:
        """执行只读 SQL 查询（仅支持 SELECT）。"""
        sql_stripped = sql.strip().upper()
        if not sql_stripped.startswith("SELECT"):
            return "错误：仅允许执行 SELECT 查询。"

        sql_lower = sql.lower()
        from_idx = sql_lower.find("from ")
        if from_idx == -1:
            return "错误：SQL 语法错误，未找到表名"

        table_name = sql_lower[from_idx + 5 :].strip().split()[0].strip(";")
        table = database_schema.get(table_name)
        if not table:
            return f"错误：表 '{table_name}' 不存在"

        results = table["data"]
        if "where" in sql_lower:
            # 简化 WHERE 处理（演示用）
            pass

        if "count(" in sql_lower:
            return json.dumps({"count": len(results)}, ensure_ascii=False)

        return json.dumps(results, ensure_ascii=False, indent=2)

    @tool
    def list_tables() -> str:
        """列出数据库中所有的表。"""
        return f"数据库中的表：{', '.join(database_schema.keys())}"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.2)

    # 创建 SQL Agent
    sql_agent = create_agent(
        model=model,
        tools=[list_tables, get_table_schema, execute_sql_query],
        checkpointer=InMemorySaver(),
        system_prompt="""你是一个数据库查询助手。
工作流程：
1. 先用 list_tables 查看有哪些表
2. 用 get_table_schema 了解表结构
3. 用 execute_sql_query 执行查询（只允许 SELECT）""",
    )

    # 测试
    print("\n--- 测试：查询 orders 表数据 ---")
    config = {"configurable": {"thread_id": "sql-session-001"}, "callbacks": [langfuse_handler]}

    result = sql_agent.invoke(
        {"messages": [("user", "orders 表有哪些数据？帮我查询所有记录")]},
        config=config,
    )
    print(f"用户：orders 表有哪些数据？")
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
