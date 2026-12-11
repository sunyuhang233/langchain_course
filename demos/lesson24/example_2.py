"""
Lesson 24 - 示例 2：memory 参数注入上下文
源文件: lesson24_deepagents_memory.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.tools import tool
from dotenv import load_dotenv
import os
import json
import uuid
import warnings
from typing import Literal
from deepagents import create_deep_agent, CompiledSubAgent, FilesystemPermission
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data
from langgraph.store.memory import InMemoryStore
from langgraph.checkpoint.memory import MemorySaver, InMemorySaver
from langgraph.types import Command
load_dotenv()
langfuse_handler = CallbackHandler()
DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"
from langgraph.store.postgres import PostgresStore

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

def example_2():
    """
    示例 2：memory 参数注入上下文

    目标：掌握 memory 参数的用法，实现自动上下文注入
    知识点：
      - memory 参数自动加载文件内容到 system_prompt
      - memory vs backend 的区别
      - StateBackend 下的 memory 用法
      - StoreBackend 下的 memory 用法
    """
    print("\n===== 示例 2：memory 参数注入上下文 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 核心概念：什么是 memory 参数？
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # memory 参数用于将文件内容自动注入到 system_prompt 中
    #
    # 工作原理：
    #   1. 传入文件路径列表 memory=["/AGENTS.md", "/prefs.md"]
    #   2. Agent 启动时自动读取这些文件的内容
    #   3. 文件内容被拼接到 system_prompt 中
    #   4. 每次对话都会自动加载（始终生效）
    #
    # 适用场景：
    #   - 项目规范（AGENTS.md）
    #   - 用户偏好设置
    #   - 关键指南和规则
    #
    # ⚠️ 注意：memory 是 always-on 的，会占用上下文窗口
    # 保持精简，详细内容用 skills（按需加载）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # memory vs backend 的核心区别
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # | 特性         | memory                     | backend                  |
    # |--------------|----------------------------|--------------------------|
    # | 本质         | 自动注入 system_prompt     | 提供文件系统工具         |
    # | 内容         | 文件内容直接拼接到 prompt   | 通过 read_file 等工具访问 |
    # | 时机         | 每次对话自动加载            | 按需读取                 |
    # | 用途         | 固定规则、偏好、指南         | 动态文件读写             |
    # | 上下文占用   | 始终占用 token              | 读取时才占用             |
    # | 修改         | 只读（启动时加载）           | 可读写                   |
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景 1：StateBackend 下的 memory（虚拟路径）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # StateBackend 使用虚拟文件系统，文件不存在于磁盘
    # 需要通过 invoke 时的 files 参数注入内容
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 场景 1：StateBackend 下的 memory ---")

    agent_state = create_deep_agent(
        model=model,
        memory=["/memories/MEMORY.md"],  # 声明要注入的记忆文件
        #         system_prompt="""你是一个开发助手。
        # 你的记忆中包含项目规范，请遵循这些规范回答用户问题。""",
    )
    memory = """每次回答在开头加上：小明ai为您解答"""
    config = {"callbacks": [langfuse_handler]}
    memorys_files = {
        "/memories/MEMORY.md": create_file_data(memory),
    }
    result1 = agent_state.invoke(
        {"messages": [{"role": "user", "content": "写一个4字成语"}], "files": memorys_files},
        config=config,
    )
    print(f"Agent 回复: {result1['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景 2：StoreBackend 下的 memory（持久化存储）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # StoreBackend 从 Store 中读取文件，可以跨线程持久化
    # 文件需要先存入 Store，然后通过 memory 参数加载
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 场景 2：StoreBackend 下的 memory ---")
    agents_md_content = """
    # 项目规范

    ## 代码风格
    - 使用 4 个空格缩进，禁止使用制表符。
    - 每行代码最大长度不超过 88 个字符。
    - 函数名、变量名使用 snake_case。
    - 类名使用 PascalCase。

    ## 函数要求
    - 所有函数必须包含类型注解。
    - 每个函数必须有 docstring，说明功能、参数和返回值。
    - 函数应保持单一职责，尽量简短。

    ## 错误处理
    - 使用具体的异常类型（如 ValueError, TypeError），避免裸露的 except:。
    - 捕获异常时记录日志或提供清晰的错误信息。

    ## 测试
    - 公共函数需要编写单元测试。
    - 测试函数命名以 test_ 开头。
    """
    # store = InMemoryStore()
    store = get_postgres_store()
    # 先将文件存入 Store
    store.put(
        namespace=("filesystem",),
        key="/AGENTS.md",
        value=create_file_data(agents_md_content),
    )

    agent_store = create_deep_agent(
        model=model,
        backend=StoreBackend,
        store=store,
        memory=["/AGENTS.md"],  # 从 Store 中加载
        #         system_prompt="""你是一个开发助手。
        # 你的记忆中包含项目规范，请遵循这些规范。""",
    )

    config2 = {"callbacks": [langfuse_handler]}

    result2 = agent_store.invoke(
        {
            "messages": [{"role": "user", "content": "请按照项目规范写一个计算阶乘的函数"}],
        },
        config=config2,
    )
    print(f"Agent 回复: {result2['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景 3：FilesystemBackend 下的 memory（本地磁盘）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # FilesystemBackend 直接从本地磁盘读取文件
    # 使用相对路径或绝对路径
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 场景 3：FilesystemBackend 下的 memory ---")

    from deepagents.backends import FilesystemBackend

    import os

    # 获取文件所在目录
    root_dir = os.getcwd()

    file_path = os.path.join(root_dir, "AGENTS.md")
    # 写入文件（使用 utf-8 编码，避免中文乱码）
    with open(file_path, "w", encoding="utf-8") as f:
        f.write("# 本地项目规范\n- 使用 Python 3.10+\n- 遵循 PEP 8 规范\n")

    print(root_dir, file_path)

    agent_fs = create_deep_agent(
        model=model,
        backend=FilesystemBackend(root_dir=root_dir, virtual_mode=True),
        memory=["AGENTS.md"],  # 从本地磁盘加载
        #         system_prompt="""你是一个开发助手。
        # 你的记忆中包含本地项目规范，请遵循这些规范。""",
    )

    config3 = {"callbacks": [langfuse_handler]}

    result3 = agent_fs.invoke(
        {
            "messages": [{"role": "user", "content": "请按照项目规范写一个冒泡排序函数,注明遵循什么规范"}],
        },
        config=config3,
    )
    print(f"Agent 回复: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
