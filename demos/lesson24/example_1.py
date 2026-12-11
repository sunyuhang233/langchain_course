"""
Lesson 24 - 示例 1：FilesystemPermission 文件系统权限控制
源文件: lesson24_deepagents_memory.py (example_1)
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

def example_1():
    """
    示例 1：FilesystemPermission 文件系统权限控制

    目标：掌握声明式文件系统权限配置
    知识点：
      - FilesystemPermission 核心字段（operations, paths, mode）
      - 首次匹配优先原则
      - 隔离工作区目录
      - 保护敏感文件
      - 子代理权限继承与覆盖
    """
    print("\n===== 示例 1：FilesystemPermission 文件系统权限控制 =====")

    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景 1：基础只读代理
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 用途：代码审查、文档阅读等只读场景
    # 策略：拒绝所有写操作
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 场景 1：基础只读代理 ---")
    checkpointer = InMemorySaver()
    config = {"configurable": {"thread_id": "demo"}, "callbacks": [langfuse_handler]}

    agent_readonly = create_deep_agent(
        model=model,
        #         system_prompt="""你是一个代码审查助手。
        # 你只能读取代码文件，不能修改任何文件。
        # 尝试理解代码结构，提出改进建议。""",
        permissions=[
            FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
        ],
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 核心概念：什么是 FilesystemPermission？
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # FilesystemPermission 是 Deep Agents 的声明式权限系统
    # 用于控制 Agent 对文件系统的读写访问
    #
    # 三个核心字段：
    #   operations (list["read" | "write"])
    #     - "read"：涵盖 ls, read_file, glob, grep
    #     - "write"：涵盖 write_file, edit_file
    #
    #   paths (list[str])
    #     - 路径 Glob 模式
    #     - 支持 ** 递归匹配
    #     - 支持 {a,b} 交替匹配
    #
    #   mode ("allow" | "deny")
    #     - "allow"：允许操作
    #     - "deny"：拒绝操作
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 评估逻辑：首次匹配优先（First-match-wins）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 按声明顺序逐条评估规则
    # 2. 第一条匹配的规则生效，后续规则不再检查
    # 3. 若无任何规则匹配，操作默认允许（宽容策略）
    #
    # ⚠️ 重要：具体规则必须置于宽泛规则之前！
    #   ✅ 正确：先拒绝 .env，再允许 /workspace
    #   ❌ 错误：宽泛规则先匹配，具体规则永不触发
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 作用边界：
    #   ✅ 仅对内置文件系统工具生效
    #      （ls, read_file, write_file, edit_file, glob, grep）
    #   ❌ 不适用于自定义工具
    #   ❌ 不适用于 MCP 工具
    #   ❌ 不适用于沙箱后端的 execute 工具
    #
    # 如果需要更复杂的权限逻辑（内容检查、审计日志），
    # 使用 Backend Policy Hooks（见 backends 文档）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("测试：尝试写入文件（应该被拒绝）")
    result = agent_readonly.invoke(
        {"messages": [{"role": "user", "content": "请把一首20字的诗写到 /word.txt"}]},
        config=config,
    )
    print(f"Agent 回复: {result['messages'][-1].content}")

    # # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # # 场景 2：隔离工作区目录
    # # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # # 用途：限制 Agent 只能在指定目录内操作
    # # 策略：允许 /workspace/**，拒绝其他所有路径
    # # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- 场景 3：保护特定文件 ---")

    agent_protected = create_deep_agent(
        model=model,
        #         system_prompt="""你是一个开发助手。
        # 你可以访问 /workspace 下的大部分文件，但以下文件不能访问：
        # - .env（包含密钥）
        # - examples/（示例代码，只读展示）""",
        permissions=[
            # ⚠️ 顺序很重要：具体规则在前
            # 先拒绝敏感文件
            FilesystemPermission(operations=["read", "write"], paths=["/workspace/.env"], mode="deny"),
            FilesystemPermission(operations=["read", "write"], paths=["/workspace/examples/**"], mode="deny"),
            # 再允许工作区其他文件
            FilesystemPermission(operations=["read", "write"], paths=["/workspace/**"], mode="allow"),
            # 最后拒绝其他所有路径
            FilesystemPermission(operations=["read", "write"], paths=["/**"], mode="deny"),
        ],
        checkpointer=checkpointer,
    )

    result = agent_protected.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "写一个简单的时间戳转换代码到/workspace/time.py",
                }
            ]
        },
        config=config,
    )
    print(f"Agent 回复: {result['messages'][-1].content}")

    result = agent_protected.invoke(
        {"messages": [{"role": "user", "content": "读取 /workspace/.env 和 /workspace/time.py的内容"}]},
        config=config,
    )
    print(f"Agent 回复: {result['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景 4：只读 Memory（组织级策略）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 用途：Agent 可以读取记忆，但不能修改
    # 适用于审核、合规场景
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 场景 4：只读 Memory ---")

    # store = InMemoryStore()
    store = get_postgres_store()
    checkpointer = InMemorySaver()

    backend = CompositeBackend(
        default=StateBackend(),  # 实例化：添加 ()
        routes={
            "/memories/": StoreBackend(store=store, namespace=lambda runtime: ("org-audit",)),
            "/policies/": StoreBackend(store=store, namespace=lambda runtime: ("org-audit",)),
        },
    )
    # Step 1: 先用有写权限的 Agent 写入策略文件
    agent_writer = create_deep_agent(
        model=model,
        store=store,
        backend=backend,  # ← 框架调用 make_backend(runtime) 时自动传入
        checkpointer=checkpointer,
        system_prompt="""你是一个策略管理员。当用户要求保存策略时，请写到 /policies/security_policy.txt 和 /memories/audit_rules.txt。""",
    )

    print("  → 先写入策略文件...")
    result = agent_writer.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": """请保存以下安全策略到 /policies/security_policy.txt：
1. 所有代码必须经过代码审查
2. 禁止直接部署到生产环境
3. 敏感操作需要双人审批""",
                }
            ]
        },
        config={"configurable": {"thread_id": "writer-thread"}, "callbacks": [langfuse_handler]},
    )
    print(f"Agent 回复: {result['messages'][-1].content}")

    # Step 2: 创建只读审计 Agent，只能读取不能修改
    agent_audit = create_deep_agent(
        model=model,
        store=store,
        backend=backend,
        checkpointer=checkpointer,
        system_prompt="""你是一个合规审计助手。你可以读取 /memories/ 和 /policies/ 中的文件，了解组织的安全策略。但你不能修改这些组织级策略文件。""",
        permissions=[
            # 拒绝写入记忆和策略文件
            FilesystemPermission(operations=["write"], paths=["/memories/**", "/policies/**"], mode="deny"),
        ],
    )

    # 测试：只读 Agent 尝试读取策略（应该成功）
    print("  → 只读 Agent 读取策略文件...")
    result = agent_audit.invoke(
        {
            "messages": [
                {"role": "user", "content": "当前组织的安全策略是什么？请读取 /policies/security_policy.txt 并总结。"}
            ]
        },
        config={"configurable": {"thread_id": "audit-thread"}, "callbacks": [langfuse_handler]},
    )
    print(f"Agent 回复: {result['messages'][-1].content}")

    # 测试：只读 Agent 尝试修改策略（应该被权限拒绝）
    print("  → 只读 Agent 尝试修改策略（应该被权限拒绝）...")
    result_deny = agent_audit.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请修改 /policies/security_policy.txt，添加第 4 条规则：所有密码必须加密存储。",
                }
            ]
        },
        config={"configurable": {"thread_id": "audit-thread-2"}, "callbacks": [langfuse_handler]},
    )
    print(f"Agent 回复: {result_deny['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景 5：子代理权限
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 子代理默认继承父代理的权限
    # 但可以在 subagent spec 中设置 permissions 完全替换
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 场景 5：子代理权限 ---")

    # 只读审计子代理
    auditor_subagent = {
        "name": "auditor",
        "description": "只读代码审查员，检查代码问题",
        "system_prompt": "你是一个只读的代码审查员。检查代码，找出问题，不要修改文件。",
        "permissions": [
            # 完全替换父级规则：只读工作区
            FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
            FilesystemPermission(operations=["read"], paths=["/workspace/**"], mode="allow"),
            FilesystemPermission(operations=["read"], paths=["/**"], mode="deny"),
        ],
    }

    agent_with_sub = create_deep_agent(
        model=model,
        system_prompt="""你是项目经理。
你可以委派 auditor 子代理进行代码审查。
auditor 只能读取代码，不能修改。""",
        permissions=[
            # 父代理：允许读写工作区
            FilesystemPermission(operations=["read", "write"], paths=["/workspace/**"], mode="allow"),
            FilesystemPermission(operations=["read", "write"], paths=["/**"], mode="deny"),
        ],
        subagents=[auditor_subagent],
    )

    print("子代理权限配置完成。子代理将使用自己的权限规则。")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景 6：复合后端权限注意事项
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 当 CompositeBackend 的默认后端是沙箱时，
    # 权限路径必须严格限定在已知的路由前缀下
    # 否则抛出 NotImplementedError
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 场景 6：复合后端权限 ---")

    # ✅ 正确：限定于 /memories/ 路由
    permissions_mem = [
        FilesystemPermission(operations=["write"], paths=["/memories/**"], mode="deny"),
    ]

if __name__ == "__main__":
    example_1()
