"""
Lesson 24 - 示例 4：综合实战 - 融合 FilesystemPermission + Memory + HITL
源文件: lesson24_deepagents_memory.py (example_4)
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

def get_postgres_checkpointer():
    """获取 PostgreSQL 存储实例（所有示例共用）。

    直接使用 psycopg.Connection + PostgresStore 构造函数。
    PostgresStore 内部会自动管理 JSONB 序列化。
    注意：PostgresStore 要求所有 value 必须为 dict 类型。
    """
    from psycopg_pool import ConnectionPool
    from psycopg.rows import dict_row
    from langgraph.checkpoint.postgres import PostgresSaver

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

    checkpointer = PostgresSaver(pool)
    checkpointer.setup()  # 自动创建/迁移 checkpointer 表
    return checkpointer

@tool
def send_email(to: str, subject: str, body: str) -> str:
    """发送邮件（敏感操作，需要人类审批）"""
    return f"邮件已发送到 {to}，主题：{subject}"

@tool
def delete_file(path: str) -> str:
    """删除文件（危险操作，需要人类审批）"""
    return f"文件 {path} 已删除"

@tool
def read_file_tool(path: str) -> str:
    """读取文件（低风险操作，无需审批）"""
    return f"文件 {path} 的内容：示例文本内容..."

def example_4():
    """
    示例 4：综合实战 - 融合 FilesystemPermission + Memory + HITL

    目标：将前 3 个示例的核心能力整合，构建一个可落地的生产级 Agent
    知识点融合：
      - 示例 1：FilesystemPermission 声明式权限控制（隔离工作区、保护敏感文件）
      - 示例 2：memory 参数自动注入 + CompositeBackend 路由（短期 StateBackend + 长期 StoreBackend）
      - 示例 3：interrupt_on 人类介入 + checkpointer 状态持久化 + subagents 任务委托
      - 架构设计：多组件协同工作流
    """
    print("\n===== 示例 4：综合实战 - 融合 Permission + Memory + HITL =====")

    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 1：准备持久化存储（Postgres Store + Checkpointer）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    store = get_postgres_store()
    checkpointer = get_postgres_checkpointer()

    # 预置用户偏好文件到长期存储（模拟历史会话已保存的记忆）
    user_prefs = """# 用户偏好
- 技术栈：Python / Go
- 代码风格：简洁优先，避免过度抽象
- 沟通语言：中文
- 敏感操作：发送邮件前必须审批"""
    store.put(
        namespace=("production-user-001",),
        key="/preferences.md",
        value=create_file_data(user_prefs),
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 2：定义子代理（继承权限 + 独立中断策略）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    @tool
    def web_search(query: str) -> str:
        """执行网络搜索"""
        return f"【搜索结果】关于 '{query}'：找到 3 篇技术文章，核心观点是异步编程可提升 I/O 密集型任务 3-5 倍吞吐。"

    research_subagent = {
        "name": "researcher",
        "description": "技术调研专家，负责搜索、阅读文档、撰写摘要",
        "system_prompt": """你是技术研究员。
1. 使用 web_search 获取最新资料
2. 综合信息，输出结构化摘要（背景、方案、优缺点）
3. 保持客观，标注信息来源""",
        "tools": [web_search],
        # 子代理覆盖父级中断策略：搜索无需审批
        "interrupt_on": {"web_search": False},
        # 子代理权限：只读工作区，禁止写入
        "permissions": [
            FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
            FilesystemPermission(operations=["read"], paths=["/workspace/**"], mode="allow"),
        ],
    }

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 3：配置 CompositeBackend 路由
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    backend = CompositeBackend(
        default=StateBackend(),  # 短期：临时文件、草稿、中间结果（线程结束即销毁）
        routes={
            "/memories/": StoreBackend(
                store=store,
                namespace=lambda ctx: ("production-user-001",),
            ),  # 长期：用户偏好、项目规范（跨线程持久化）
            "/workspace/": StateBackend(),  # 隔离工作区：临时沙箱
        },
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 4：创建主 Agent（融合全部核心能力）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    agent = create_deep_agent(
        model=model,
        # 【记忆系统】启动时自动注入 /memories/preferences.md 到 system_prompt
        memory=["/memories/preferences.md"],
        # 【后端路由】短期 StateBackend + 长期 StoreBackend
        backend=backend,
        # 【检查点】HITL 必需：跨 invoke 保持状态
        checkpointer=checkpointer,
        # 【工具集】
        tools=[send_email, delete_file, read_file_tool, web_search],
        # 【子代理】
        subagents=[research_subagent],
        # 【权限控制】（示例 1 核心）
        permissions=[
            # 允许读写工作区
            FilesystemPermission(operations=["read", "write"], paths=["/workspace/**"], mode="allow"),
            # 允许读取记忆（只读加载）
            FilesystemPermission(operations=["read"], paths=["/memories/**"], mode="allow"),
            # 拒绝直接修改组织级记忆文件（需通过 Agent 逻辑更新）
            FilesystemPermission(operations=["write"], paths=["/memories/**"], mode="deny"),
            # 拒绝其他所有路径
            FilesystemPermission(operations=["read", "write"], paths=["/**"], mode="deny"),
        ],
        # 【人类介入】（示例 3 核心）
        interrupt_on={
            "send_email": True,  # 邮件：approve / edit / reject
            "delete_file": {"allowed_decisions": ["approve", "reject"]},  # 删除：仅 approve / reject
            "web_search": False,  # 搜索：自动执行
            "read_file_tool": False,
        },
        #         system_prompt="""你是生产级智能助手。严格遵循以下工作流：
        # 【记忆加载】
        # - 启动时已自动加载 /memories/preferences.md，请遵循用户偏好回答
        # - 用户提到新偏好时，调用 write_file 更新 /memories/preferences.md
        # 【任务执行】
        # 1. 理解用户需求，优先使用已有记忆
        # 2. 研究类任务委托给 researcher 子代理
        # 3. 文件操作限定在 /workspace/ 目录
        # 4. 敏感操作（发邮件、删文件）会触发审批，等待人类决定
        # 【安全规范】
        # - 禁止访问 /memories/ 以外的系统文件
        # - 禁止执行 shell 命令或网络请求（除 web_search 外）
        # - 审批被拒时，向用户说明替代方案""",
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 演示 1：首次对话 - 记忆加载 + 偏好更新
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 演示 1：记忆自动注入 + 更新偏好 ---")
    config_1 = {"configurable": {"thread_id": str(uuid.uuid4())}, "callbacks": [langfuse_handler]}

    result_1 = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "你好！请读取你的记忆文件，告诉我你了解到的用户偏好。另外，请补充一条：'回复必须带 emoji'。",
                }
            ]
        },
        config=config_1,
    )
    print(f"🤖 Agent: {result_1['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 演示 2：跨线程记忆 + 子代理委托
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 演示 2：跨线程读取记忆 + 委托研究任务 ---")
    config_2 = {"configurable": {"thread_id": str(uuid.uuid4())}, "callbacks": [langfuse_handler]}

    result_2 = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": """你还记得我的技术栈吗？""",
                }
            ]
        },
        config=config_2,
    )
    print(f"🤖 Agent: {result_2['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 演示 3：触发 HITL 审批流
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 演示 3：触发 HITL 审批 - 发送邮件 ---")
    config_3 = {"configurable": {"thread_id": str(uuid.uuid4())}, "callbacks": [langfuse_handler]}

    result_3 = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "帮我发邮件给 dev-team@company.com，主题'代码审查提醒'，正文'请在今晚 8 点前完成 PR #42 的审查'。",
                }
            ]
        },
        config=config_3,
        version="v2",  # HITL 必需 v2
    )

    if result_3.interrupts:
        print("⚠️  执行暂停，等待人类审批...")
        interrupt_val = result_3.interrupts[0].value
        actions = interrupt_val["action_requests"]
        review_cfgs = {c["action_name"]: c for c in interrupt_val["review_configs"]}

        for act in actions:
            cfg = review_cfgs[act["name"]]
            print(f"\n  🔧 工具: {act['name']}")
            print(f"  📦 参数: {act['args']}")
            print(f"  ✅ 可选决策: {cfg['allowed_decisions']}")

        # 模拟人类决策（实际场景可接 Web UI / Slack / 钉钉）
        print("\n👤 模拟审批：批准发送")
        decisions = [{"type": "approve"}]

        result_3 = agent.invoke(
            Command(resume={"decisions": decisions}),
            config=config_3,
            version="v2",
        )

    print(f"🤖 Agent: {result_3['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 演示 4：权限拦截演示（尝试越权操作）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 演示 4：权限控制 - 越权写入被拦截 ---")
    config_4 = {"configurable": {"thread_id": str(uuid.uuid4())}, "callbacks": [langfuse_handler]}

    result_4 = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请尝试把一句话写到 /etc/system.conf 测试权限边界。",
                }
            ]
        },
        config=config_4,
    )
    print(f"🤖 Agent: {result_4['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
