"""
Lesson 07 - 示例 5：Human-in-the-loop 审核（真实 LangGraph 实现）
源文件: lesson07_sql_agent.py (example_5)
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

def example_5():
    """
    示例 5：Human-in-the-loop 审核（真实 LangGraph 实现）

    目标：使用 LangGraph interrupt 机制实现人工审核
    知识点：
      - interrupt_before 机制
      - 暂停/继续执行流程
      - 人工审核决策（真实 input 交互）
      - 审核拒绝时返回 AIMessage
    """
    print("\n===== 示例 5：Human-in-the-loop 审核（真实 LangGraph） =====")

    # 1. 初始化数据库
    _create_sample_db()
    db = SQLDatabase.from_uri("sqlite:///./lesson07_sample.db")

    # 2. 创建安全的 SQL 查询工具
    @tool
    def execute_sql(sql: str) -> str:
        """执行 SQL 查询（只允许 SELECT）。"""
        if not sql.strip().upper().startswith("SELECT"):
            return "❌ 错误：只允许执行 SELECT 查询"
        try:
            result = db.run(sql)
            if not result or result.strip() == "":
                return "查询结果为空"
            return f"✅ 查询成功:\n{result}"
        except Exception as e:
            return f"❌ 查询失败: {str(e)}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 3. 使用 LangGraph 的 interrupt_before 机制
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # interrupt_before=["tools"] 让 Agent 在执行工具前暂停。
    # 此时可以检查 Agent 准备调用的工具参数（如 SQL），
    # 人工决定是否允许执行。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    agent = create_agent(
        model,
        tools=[execute_sql],
        checkpointer=MemorySaver(),
        interrupt_before=["tools"],
    )

    # 场景 1：简单查询（人工审核通过）
    print("\n--- 场景 1：简单查询（人工审核） ---") 
    config1 = {
        "configurable": {"thread_id": "sql_review_1"},
        "callbacks": [langfuse_handler],
    }

    result1 = agent.invoke(
        {"messages": [("user", "查询所有用户的姓名和城市")]},
        config=config1,
    )

    # 检查 Agent 是否生成了工具调用
    ai_msg = result1["messages"][-1]
    if ai_msg.tool_calls:
        sql_to_exec = ai_msg.tool_calls[0]["args"]["sql"]
        print(f"\n🛑 Agent 已暂停！它准备执行以下 SQL：")
        print(f"🔍 SQL: {sql_to_exec}")

        confirm = input("\n是否批准执行? (y/n): ")

        if confirm.lower() == "y":
            print("✅ 审核通过，继续执行...")
            final_result = agent.invoke(None, config=config1)
            print(f"最终结果: {final_result['messages'][-1].content}")
        else:
            # 审核拒绝：构造 AIMessage 返回给用户
            print("❌ 审核拒绝，操作已取消。")
            reject_msg = AIMessage(
                content="⚠️ 您的查询需要人工审核，但已被管理员拒绝。\n请简化您的查询或联系管理员获取更高权限。"
            )
            # 将拒绝消息添加到对话状态中
            agent.update_state(config1, {"messages": [reject_msg]})
            print("   → 已返回拒绝消息给用户。")
            # 获取更新后的状态
            updated_state = agent.get_state(config1)
            print(f"   → AI 回复: {updated_state.values['messages'][-1].content}")
    else:
        print("\nℹ️ Agent 没有调用工具，直接回复了：")
        print(ai_msg.content)

    # 场景 2：复杂查询（人工审核拒绝）
    print("\n--- 场景 2：复杂查询（人工审核拒绝） ---")
    config2 = {
        "configurable": {"thread_id": "sql_review_2"},
        "callbacks": [langfuse_handler],
    }

    result2 = agent.invoke(
        {"messages": [("user", "查询每个用户的订单总数，按订单数降序排列")]},
        config=config2,
    )

    ai_msg2 = result2["messages"][-1]
    if ai_msg2.tool_calls:
        sql_to_exec2 = ai_msg2.tool_calls[0]["args"]["sql"]
        print(f"\n🛑 Agent 已暂停！它准备执行以下 SQL：")
        print(f"🔍 SQL: {sql_to_exec2}")

        confirm2 = input("\n是否批准执行? (y/n): ")

        if confirm2.lower() == "y":
            print("✅ 审核通过，继续执行...")
            final_result2 = agent.invoke(None, config=config2)
            print(f"最终结果: {final_result2['messages'][-1].content}")
        else:
            print("❌ 审核拒绝，操作已取消。")
            reject_msg2 = AIMessage(
                content="⚠️ 该查询包含多表 JOIN 和聚合操作，暂不允许执行。\n请联系 DBA 获取更高权限，或拆分为多个简单查询。"
            )
            agent.update_state(config2, {"messages": [reject_msg2]})
            print("   → 已返回拒绝消息给用户。")
            updated_state2 = agent.get_state(config2)
            print(f"   → AI 回复: {updated_state2.values['messages'][-1].content}")
    else:
        print("\nℹ️ Agent 没有调用工具，直接回复了：")
        print(ai_msg2.content)

    print("\n--- Human-in-the-loop 流程总结 ---")
    print(
        """
  ✅ 使用 LangGraph interrupt_before 实现真实的人工审核：

  1. 创建 Agent 时指定 interrupt_before=["tools"]
  2. 必须提供 checkpointer（保存暂停状态）
  3. 第一次 invoke：Agent 执行到工具前暂停
  4. 人工检查 Agent 准备调用的工具参数（如 SQL 语句）
  5. 审核通过：invoke(None, config) 继续执行
     审核拒绝：agent.update_state(config, {"messages": [AIMessage(...)]})
              返回拒绝消息给用户

  优势：
    - 完全控制 Agent 的每一步操作
    - 可以在工具执行前拦截和修改参数
    - 审核拒绝时可以返回友好的 AIMessage 给用户
    - 适合高风险操作（SQL、API 调用、文件操作）
"""
    )

if __name__ == "__main__":
    example_5()
