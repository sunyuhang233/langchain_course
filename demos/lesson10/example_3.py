"""
Lesson 10 - 示例 3：记忆检索与搜索
源文件: lesson10_long_term_memory.py (example_3)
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

def example_3():
    """
    示例 3：记忆检索与搜索

    目标：掌握长期记忆的检索能力
    知识点：
      - 全文搜索
      - 按条件过滤
      - 相关性排序
    """
    print("\n===== 示例 3：记忆检索与搜索 =====")

    store = get_postgres_store()

    store.put(
        ("notes", "datas"),
        "note_1",
        {"title": "Python 装饰器", "content": "装饰器用于修改函数行为", "tags": ["python", "编程"]},
    )
    store.put(
        ("notes", "datas"),
        "note_2",
        {"title": "机器学习基础", "content": "机器学习是 AI 的核心", "tags": ["AI", "机器学习"]},
    )
    store.put(
        ("notes", "datas"),
        "note_3",
        {"title": "Git 使用技巧", "content": "Git 是版本控制工具", "tags": ["git", "编程"]},
    )

    @tool
    def search_notes(keyword: str) -> str:
        """
        搜索笔记。

        参数:
            keyword: 搜索关键词
        """
        # 使用 filter 过滤（演示参数用法）
        # notes = store.search(("notes", "datas"), filter={"tags": ["python"]})
        # 这里用 search() 获取所有笔记，再手动过滤关键词
        notes = store.search(("notes", "datas"))  # 获取 namespace 下所有条目
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # store.search() 常用参数详解
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # search(namespace_prefix, query=None, filter=None, limit=10, offset=0)
        #
        #   namespace_prefix : tuple[str, ...]  【必需】
        #     命名空间前缀匹配。例：("notes",) 会匹配 ("notes", "datas") 下的所有条目。
        #     类似文件系统的目录搜索：search("docs/") → 返回 docs/ 下的所有文件。
        #
        #   filter : dict  【常用】
        #     按 value 中的字段值过滤。例：filter={"type": "article"} 只返回 value 中
        #     包含 {"type": "article"} 的条目。
        #
        #   limit : int  【常用】
        #     最多返回多少条结果，默认 10。分页时用 offset + limit 控制。
        #
        #   offset : int  【分页用】
        #     跳过前 N 条结果，用于翻页。例：limit=5, offset=5 → 返回第 6-10 条。
        #
        #   query : str  【语义搜索】
        #     自然语言查询（需要 Store 配置了 embedding 向量模型）。
        #     例：query="机器学习应用" → 返回语义相近的条目。
        #     注意：PostgresStore 默认不支持向量搜索，需额外配置。
        #
        #   返回值：list[SearchItem]，每个 item 有 .key、.value、.namespace 等属性。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        # 预存笔记
        results = []

        for note in notes:
            if (
                keyword.lower() in note.value.get("title", "").lower()
                or keyword.lower() in note.value.get("content", "").lower()
                or keyword.lower() in " ".join(note.value.get("tags", [])).lower()
            ):
                results.append(note.value)

        if not results:
            return f"未找到包含 '{keyword}' 的笔记"

        output = f"找到 {len(results)} 条笔记:\n"
        for i, note in enumerate(results, 1):
            output += f"\n{i}. {note['title']}\n   {note['content']}\n   标签: {', '.join(note['tags'])}"

        return output

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model, tools=[search_notes], system_prompt="你是一个笔记管理助手，帮助搜索和管理笔记。", store=store
    )

    print("\n--- 测试 1：搜索 Python 相关 ---")
    result1 = agent.invoke({"messages": [("user", "搜索关于 Python 的笔记")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：搜索编程相关 ---")
    result2 = agent.invoke(
        {"messages": [("user", "搜索所有跟编程相关的内容")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
