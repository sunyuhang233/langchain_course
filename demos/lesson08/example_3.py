"""
Lesson 08 - 示例 3：跨对话上下文（Store）
源文件: lesson08_context_engineering.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from langgraph.store.memory import InMemoryStore
from langgraph.store.sqlite import SqliteStore
from langgraph.types import Command
from langchain_core.messages import ToolMessage
from dataclasses import dataclass
from typing import Any, NotRequired
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：跨对话上下文（Store）

    目标：掌握持久化存储的使用
    知识点：
      - Store 的读写
      - 跨会话数据共享
      - 用户偏好存储
    """
    print("\n===== 示例 3：跨对话上下文（Store）=====")

    from langgraph.store.memory import InMemoryStore

    # 创建内存存储
    store = InMemoryStore()

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：InMemoryStore
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # InMemoryStore 是 LangGraph 提供的内存存储实现。
    #
    # 重要警告：
    #   数据仅存在于内存中，进程退出后全部丢失。
    #   适合开发和测试，不适合生产环境。
    #
    # 生产环境应使用：
    #   - AsyncSqliteStore（SQLite 文件持久化）
    #   - PostgresStore（PostgreSQL 数据库）
    #
    # 但 InMemoryStore 的 API 与持久化 Store
    # 完全相同，所以学习成本可以迁移。
    #
    # ━━ Checkpointer vs Store 架构对比 ━━
    #
    # LangGraph 提供两种状态管理机制：
    #
    # ┌──────────────────┬──────────────────────┬──────────────────────┐
    # │                  │ Checkpointer         │ Store                │
    # ├──────────────────┼──────────────────────┼──────────────────────┤
    # │ 代表类            │ InMemorySaver        │ InMemoryStore        │
    # │                  │ MemorySaver          │                      │
    # ├──────────────────┼──────────────────────┼──────────────────────┤
    # │ 作用范围          │ 单次会话内            │ 跨会话（长期记忆）    │
    # │                  │ （多轮对话）           │                      │
    # ├──────────────────┼──────────────────────┼──────────────────────┤
    # │ 存储内容          │ Agent 的完整状态图    │ 任意业务数据          │
    # │                  │ （消息、节点状态）      │ （用户偏好、历史）    │
    # ├──────────────────┼──────────────────────┼──────────────────────┤
    # │ 标识方式          │ thread_id            │ namespace + key      │
    # ├──────────────────┼──────────────────────┼──────────────────────┤
    # │ 使用场景          │ "记住这次对话"        │ "记住用户长期偏好"    │
    # │                  │ "中断后继续"          │ "下次登录仍记得"      │
    # ├──────────────────┼──────────────────────┼──────────────────────┤
    # │ 传入方式          │ create_agent(        │ create_agent(        │
    # │                  │   checkpointer=)     │   store=)            │
    # └──────────────────┴──────────────────────┴──────────────────────┘
    #
    # 简单类比：
    #   Checkpointer = 浏览器的 Session
    #   Store = 浏览器的 LocalStorage
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 预存一些用户偏好
    store.put(("preferences",), "user_001", {"theme": "dark", "language": "zh", "notifications": True})

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：store.put()
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Store 是 LangGraph 的分层键值存储。
    #
    # put(namespace, key, value) 参数：
    #   namespace: 元组，类似文件夹路径
    #   key:       字符串，条目名称
    #   value:     任意 JSON 可序列化数据
    #
    # 示例中 ("preferences",) 是根文件夹，
    # key="user_001" 是文件名，
    # value 是实际的字典数据。
    #
    # 相同 namespace + key 会覆盖旧值，
    # 适合存储会更新的偏好设置/Profile。
    # 不同 key 则是新增，适合存历史记录。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    store.put(("preferences",), "user_002", {"theme": "light", "language": "en", "notifications": False})

    @dataclass
    class UserContext:
        user_id: str

    @tool
    def get_user_preferences(runtime: ToolRuntime[UserContext]) -> str:
        """
        获取用户偏好设置。
        从 Store 中读取持久化数据。
        """
        user_id = runtime.context.user_id
        pref = store.get(("preferences",), user_id)
        print(pref)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：store.get()
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # store.get(namespace, key) 返回 StoreItem 对象，
        # 不是原始值！常见误区：直接打印 pref 会得到
        # 一个 StoreItem，而不是存入的字典。
        #
        # StoreItem 的属性：
        #   .value      → 存入的原始数据（dict/list/str等）
        #   .key        → key 字符串
        #   .namespace  → namespace 元组
        #   .updated_at → 最后更新时间戳
        #   .created_at → 创建时间戳
        #
        # 如果 key 不存在，返回 None（需判空）。
        # 示例：pref.value.items() 才是真正的字典。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        if pref:
            return f"用户 {user_id} 的偏好:\n" + "\n".join(f"- {k}: {v}" for k, v in pref.value.items())
        return f"用户 {user_id} 暂无偏好设置"

    @tool
    def save_user_preference(key: str, value: str, runtime: ToolRuntime[UserContext]) -> str:
        """
        保存用户偏好设置。

        参数:
            key: 偏好键名
            value: 偏好值

        返回:
            保存结果
        """
        user_id = runtime.context.user_id
        pref = store.get(("preferences",), user_id)
        preferences = pref.value if pref else {}
        preferences[key] = value
        store.put(("preferences",), user_id, preferences)
        return f"已保存: {key} = {value}"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[get_user_preferences, save_user_preference],
        system_prompt="你是一个用户偏好管理助手。",
        context_schema=UserContext,
        store=store,
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：store= 参数 in create_agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 将 Store 实例传给 create_agent 后：
    #   1. Agent 内部执行的工具函数可以访问
    #      同一个 store 实例（通过闭包或注入）
    #   2. 确保所有工具操作的是同一份数据
    #
    # 与 checkpointer= 的区别：
    #   checkpointer → 自动管理，框架自动读写
    #                  对话状态，无需手动调用
    #   store        → 手动管理，工具内需要
    #                  手动调用 store.get/put
    #
    # 两者可以同时传入，互不干扰。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- 测试 1：查询偏好 ---")
    result1 = agent.invoke(
        {"messages": [("user", "我的偏好设置是什么？")]},
        config={"callbacks": [langfuse_handler]},
        context=UserContext(user_id="user_001"),
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：保存新偏好 ---")
    result2 = agent.invoke(
        {"messages": [("user", "帮我把字体大小设置为'大'")]},
        config={"callbacks": [langfuse_handler]},
        context=UserContext(user_id="user_001"),
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
