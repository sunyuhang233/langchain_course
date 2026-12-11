"""
Lesson 10 - 示例 5：综合实战 - 个人学习助手
源文件: lesson10_long_term_memory.py (example_5)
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

def example_5():
    """
    示例 5：综合实战 - 个人学习助手

    目标：创建带长期记忆的学习助手
    知识点：
      - 学习进度追踪
      - 知识点掌握情况
      - 个性化推荐
      - 完整实现
    """
    print("\n===== 示例 5：综合实战 - 个人学习助手 =====")

    store = get_postgres_store()

    @dataclass
    class UserContext:
        user_id: str

    # 课程数据库
    courses = {
        "python_base": {"name": "Python 基础", "difficulty": "入门", "duration": "10 小时"},
        "python_advanced": {"name": "Python 进阶", "difficulty": "高级", "duration": "20 小时"},
        "ai_intro": {"name": "AI 入门", "difficulty": "入门", "duration": "8 小时"},
        "ml_practice": {"name": "机器学习实战", "difficulty": "高级", "duration": "30 小时"},
    }

    @tool
    def record_progress(course_id: str, progress: int, runtime: ToolRuntime[UserContext]) -> str:
        """
        记录学习进度。

        参数:
            course_id: 课程 ID
            progress: 进度百分比（0-100）
        """
        user_id = runtime.context.user_id
        store.put(("progress", user_id), course_id, {"progress": progress})

        course = courses.get(course_id, {"name": course_id})
        return f"已记录: {course['name']} - 进度 {progress}%"

    @tool
    def get_learning_report(runtime: ToolRuntime[UserContext]) -> str:
        """生成学习报告。"""
        user_id = runtime.context.user_id
        progress_data = store.search(("progress", user_id))

        if not progress_data:
            return "暂无学习记录"

        report = "📊 学习报告:\n"
        for item in progress_data:
            course_id = item.key
            course = courses.get(course_id, {"name": course_id})
            progress = item.value.get("progress", 0)
            status = "✅ 完成" if progress >= 100 else f"🔄 {progress}%"
            report += f"\n- {course['name']}: {status}"

        return report

    @tool
    def recommend_courses(runtime: ToolRuntime[UserContext]) -> str:
        """推荐课程。"""
        user_id = runtime.context.user_id
        progress_data = store.search(("progress", user_id))
        completed = [item.key for item in progress_data if item.value.get("progress", 0) >= 100]

        recommendations = []
        if "python_base" in completed:
            recommendations.append("python_advanced")
        if "ai_intro" in completed:
            recommendations.append("ml_practice")

        if not recommendations:
            return "推荐课程: Python 基础、AI 入门"

        rec_courses = [courses[cid]["name"] for cid in recommendations]
        return f"推荐课程:\n" + "\n".join(f"- {name}" for name in rec_courses)

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[record_progress, get_learning_report, recommend_courses],
        system_prompt="""你是一个个人学习助手，可以：
- 记录学习进度
- 生成学习报告
- 推荐适合的课程

长期保存用户的学习数据。""",
        context_schema=UserContext,
        store=store,
    )

    print("\n--- 测试 1：记录进度 ---")
    result1 = agent.invoke(
        {"messages": [("user", "我完成了 Python 基础课程的 50%")]},
        config={"configurable": {"thread_id": "learning_001"}, "callbacks": [langfuse_handler]},
        context=UserContext(user_id="U001"),
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：学习报告 ---")
    result2 = agent.invoke(
        {"messages": [("user", "生成我的学习报告")]},
        config={"configurable": {"thread_id": "learning_001"}},
        context=UserContext(user_id="U001"),
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
