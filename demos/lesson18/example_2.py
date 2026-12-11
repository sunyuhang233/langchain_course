"""
Lesson 18 - 示例 2：SQL 助理案例（技能按需加载）
源文件: lesson18_multi_agent_tools.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_2():
    """
    示例 2：SQL 助理案例（技能按需加载）

    目标：实现按需加载技能的 SQL 助理
    知识点：
      - 技能按需加载策略
      - 动态技能激活
      - 上下文感知的技能选择
    """
    print("\n===== 示例 2：SQL 助理案例（技能按需加载） =====")

    # 基础技能（始终加载）
    @tool
    def explain_sql(sql: str) -> str:
        """解释 SQL 语句的含义。"""
        explanations = {
            "SELECT": "查询语句，用于从数据库中检索数据",
            "INSERT": "插入语句，用于向数据库添加新记录",
            "UPDATE": "更新语句，用于修改现有记录",
            "DELETE": "删除语句，用于从数据库中移除记录",
            "JOIN": "连接操作，用于合并多个表的数据",
        }
        sql_upper = sql.upper()
        for kw, exp in explanations.items():
            if kw in sql_upper:
                return f"这是一个 {kw} 语句：{exp}"
        return "无法识别的 SQL 语句类型"

    # 高级技能（按需加载）
    @tool
    def optimize_query(sql: str) -> str:
        """优化 SQL 查询性能。"""
        tips = []
        if "SELECT *" in sql.upper():
            tips.append("建议：避免使用 SELECT *，明确指定需要的列")
        if "WHERE" not in sql.upper():
            tips.append("建议：添加 WHERE 子句以减少扫描行数")
        if "JOIN" in sql.upper() and "INDEX" not in sql.upper():
            tips.append("建议：确保 JOIN 字段有索引")
        if not tips:
            tips.append("SQL 结构良好，暂无优化建议")
        return "\n".join(tips)

    @tool
    def generate_index_suggestion(table: str, columns: str) -> str:
        """生成索引建议。"""
        col_list = columns.split(",")
        suggestions = []
        for col in col_list:
            col = col.strip()
            if "id" in col.lower() or "date" in col.lower():
                suggestions.append(f"建议为 {table}.{col} 创建索引")
        if not suggestions:
            suggestions.append(f"表 {table} 暂无强烈索引建议")
        return "\n".join(suggestions)

    @tool
    def estimate_query_cost(sql: str) -> str:
        """估算 SQL 查询成本。"""
        cost = "低"
        if "JOIN" in sql.upper():
            cost = "中"
        if "SUBQUERY" in sql.upper() or "SELECT (SELECT" in sql.upper():
            cost = "高"
        return f"预估查询成本：{cost}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 基础模式代理（只有基础技能）
    basic_agent = create_agent(
        model=model, tools=[explain_sql], system_prompt="""你是 SQL 助理（基础模式），可以帮你解释 SQL 语句的含义。"""
    )

    # 高级模式代理（加载全部技能）
    advanced_agent = create_agent(
        model=model,
        tools=[explain_sql, optimize_query, generate_index_suggestion, estimate_query_cost],
        system_prompt="""你是 SQL 助理（高级模式），拥有以下技能：
- explain_sql：解释 SQL 语句
- optimize_query：优化查询性能
- generate_index_suggestion：生成索引建议
- estimate_query_cost：估算查询成本

请根据用户需求选择最合适的技能。""",
    )

    # 按需加载逻辑
    def select_agent_mode(question: str) -> str:
        """根据问题复杂度选择代理模式。"""
        advanced_keywords = ["优化", "性能", "索引", "慢", "成本", "加速", "explain"]
        for kw in advanced_keywords:
            if kw in question:
                return "advanced"
        return "basic"

    # 场景 1：基础模式
    print("\n--- 场景 1：基础模式 - 解释 SQL ---")
    q1 = "SELECT * FROM users WHERE age > 18 是什么意思？"
    print(f"用户: {q1}")
    mode = select_agent_mode(q1)
    print(f"[技能加载模式] -> {mode}")

    agent1 = basic_agent if mode == "basic" else advanced_agent
    result1 = agent1.invoke({"messages": [("user", q1)]}, config={"callbacks": [langfuse_handler]})
    print(f"回复: {result1['messages'][-1].content}")

    # 场景 2：高级模式（自动触发）
    print("\n--- 场景 2：高级模式 - 性能优化 ---")
    q2 = "这个查询很慢，如何优化？SELECT * FROM orders JOIN users ON orders.user_id = users.id"
    print(f"用户: {q2}")
    mode = select_agent_mode(q2)
    print(f"[技能加载模式] -> {mode}")

    agent2 = advanced_agent
    result2 = agent2.invoke(
        {
            "messages": [
                ("user", "请帮我优化这个查询的性能：SELECT * FROM orders JOIN users ON orders.user_id = users.id")
            ]
        },
        config={"callbacks": [langfuse_handler]},
    )
    print(f"回复: {result2['messages'][-1].content}")

    # 场景 3：索引建议
    print("\n--- 场景 3：高级模式 - 索引建议 ---")
    q3 = "users 表有 id, name, email, created_at 这些列，需要什么索引？"
    print(f"用户: {q3}")

    result3 = advanced_agent.invoke(
        {"messages": [("user", "请为 users 表生成索引建议，列包括：id, name, email, created_at")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"回复: {result3['messages'][-1].content}")

    print("\n--- 按需加载总结 ---")
    print("1. 简单问题 -> 基础模式（减少资源消耗）")
    print("2. 复杂问题 -> 高级模式（加载全部技能）")
    print("3. 通过关键词自动判断加载策略")

if __name__ == "__main__":
    example_2()
