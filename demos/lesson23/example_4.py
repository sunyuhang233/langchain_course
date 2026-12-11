"""
Lesson 23 - 示例 4
源文件: lesson23_deepagents_skills.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Any
from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from langchain.tools import tool
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from deepagents.backends.utils import create_file_data
load_dotenv()
langfuse_handler = CallbackHandler()

def example_4():
    import asyncio
    from pathlib import Path
    from typing import Any

    from daytona import Daytona
    from deepagents import create_deep_agent
    from deepagents.backends import CompositeBackend, StoreBackend
    from deepagents.backends.utils import create_file_data
    from langchain.agents.middleware import AgentMiddleware, AgentState
    from daytona import Daytona, DaytonaConfig
    from langchain_daytona import DaytonaSandbox
    from langgraph.runtime import Runtime
    from langgraph.store.memory import InMemoryStore
    import os

    # Identical skill bundles for every user: one shared store namespace.
    SKILLS_SHARED_NAMESPACE = ("skills", "builtin")

    # 4. 初始化模型
    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    class SkillSandboxSyncMiddleware(AgentMiddleware[AgentState, Any, Any]):
        """Copy shared skill files from the store into the sandbox before each agent run."""

        def __init__(self, backend: CompositeBackend) -> None:
            super().__init__()
            self.backend = backend

        async def abefore_agent(self, state: AgentState, runtime: Runtime[Any]) -> None:
            store = runtime.store

            # 先在沙箱中创建有权限的目录
            # await self.backend.default.aexecute("mkdir -p /tmp/skills")
            # 创建 skills 目录（相对于工作目录）

            # await self.backend.default.aexecute("mkdir -p skills")

            files: list[tuple[str, bytes]] = []
            for item in await store.asearch(SKILLS_SHARED_NAMESPACE, limit=1000):
                key = str(item.key)
                if ".." in key or any(c in key for c in ("*", "?")):
                    msg = f"Invalid key: {key}"
                    raise ValueError(msg)
                normalized = key if key.startswith("/") else f"/{key}"
                # 使用 /workspace/skills 目录（有写权限），不走路由
                files.append((f"/skills{normalized}", item.value["content"].encode()))
                print(f"\n准备上传 /skills{normalized}")
            if files:
                responses = await self.backend.default.aupload_files(files)
                for resp in responses:
                    if resp.error:
                        print(f"上传失败: {resp.path}, 错误: {resp.error}")
                    else:
                        print(f"上传成功: {resp.path}")
                print(f"\n上传完毕，共 {len(files)} 个文件")

    async def seed_skill_store(store: InMemoryStore) -> None:
        """Load canonical skill files from disk into the shared store namespace (run once at deploy).
        You can retrieve skills from any source (local filesystem, remote URL, etc.).
        """
        skills_dir = Path(__file__).resolve().parent / "skills"
        print(f"\nskills_dir：{skills_dir}")
        for file_path in sorted(p for p in skills_dir.rglob("*") if p.is_file()):

            rel = file_path.relative_to(skills_dir).as_posix()
            key = f"/{rel}"
            print(f"\n当前key：{key}")

            await store.aput(
                SKILLS_SHARED_NAMESPACE,  # ("skills", "builtin")  ("skills",) skills.builtin skills
                key,
                create_file_data(file_path.read_text(encoding="utf-8")),
            )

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

    async def main() -> None:
        store = get_postgres_store()
        # store = InMemoryStore()
        await seed_skill_store(store)

        config = DaytonaConfig(api_key=os.getenv("DAYTONA_API_KEY"), api_url=os.getenv("DAYTONA_API_URL"))
        # 1. 创建 Daytona 客户端（会自动读取环境变量）
        daytona_client = Daytona(config)
        from daytona import CreateSandboxFromImageParams
        from daytona.common.image import Image

        # 创建镜像时预设工作目录为 /skills
        image = Image.base("python:3.12-slim").workdir("/skills")

        params = CreateSandboxFromImageParams(image=image)
        sandbox = daytona_client.create(params)

        # 2. 创建沙箱实例
        # sandbox = daytona_client.get("e92efcb1-daf1-4c64-aa94-b82f0725dd17")
        # sandbox = daytona_client.create()

        # 3. 包装为 Deep Agent 后端
        sandbox_backend = DaytonaSandbox(sandbox=sandbox)

        backend = CompositeBackend(
            default=sandbox_backend,
            routes={
                "/skills/": StoreBackend(
                    store=store,
                    namespace=lambda _rt: SKILLS_SHARED_NAMESPACE,
                ),
            },
        )

        try:
            agent = create_deep_agent(
                model=model,
                backend=backend,
                skills=["/skills/"],
                store=store,
                middleware=[SkillSandboxSyncMiddleware(backend)],
            )
            config = {"callbacks": [langfuse_handler]}
            # result = await agent.ainvoke(
            #     {"messages": [("user", "使用calculator技能计算一下2*5+9=？")]},
            #     config=config,
            # )
            result = await agent.ainvoke(
                {"messages": [("user", "创建一个显示时间和时间戳转换的简单skill，并且运行一下")]},
                config=config,
            )
            print(result["messages"][-1].content)
        finally:
            sandbox.stop()

    if __name__ == "__main__":
        asyncio.run(main())
    return

if __name__ == "__main__":
    example_4()
