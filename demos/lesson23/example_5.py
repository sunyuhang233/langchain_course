"""
Lesson 23 - 示例 5：SandboxBackend 沙箱隔离
源文件: lesson23_deepagents_skills.py (example_5)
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

def example_5():
    """
    示例 5：SandboxBackend 沙箱隔离

    配置说明：
    - /skills/ 路径：使用 FilesystemBackend 从本地读取 SKILL.md 文件
    - 默认路径：使用 OpenSandboxBackend 执行代码（沙箱环境）
    - 中间件：在执行前将 skills 文件同步到沙箱，以便技能中的脚本可以在沙箱中运行
    - 日志包装器：打印每个操作实际在哪个 backend 执行
    """
    print("\n===== 示例 5：SandboxBackend 沙箱隔离 =====")

    from langchain.chat_models import init_chat_model
    from deepagents import create_deep_agent
    from daytona import Daytona, DaytonaConfig
    from langchain_daytona import DaytonaSandbox
    import os
    from typing import Callable

    # 4. 初始化模型
    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    from deepagents.backends import CompositeBackend, FilesystemBackend
    from langchain.agents.middleware import (
        AgentState,
        Runtime,
        AgentMiddleware,
    )
    from langchain.tools.tool_node import ToolCallRequest
    from langchain.messages import ToolMessage
    from langgraph.types import Command
    from pathlib import Path

    class SkillSandboxSyncMiddleware(AgentMiddleware):
        """将本地 skills 目录的文件同步到沙箱环境。"""

        def __init__(self, local_dir, sandbox_dir, sandbox_backend) -> None:
            super().__init__()
            self.source_dir = Path(local_dir)
            print(f"[self.source_dir]{self.source_dir}")
            self.sandbox_backend = sandbox_backend
            self.sandbox_dir = sandbox_dir

        def _collect_files(self, local_dir: Path) -> list[tuple[str, bytes]]:
            """收集目录下所有需要上传的文件。

            Args:
                local_dir: 本地目录路径
            Returns:
                (沙箱路径, 文件内容) 列表
            """
            files = []
            if not local_dir.exists():
                return files

            for file_path in local_dir.rglob("*"):
                if file_path.is_file():
                    rel_path = file_path.relative_to(self.source_dir)
                    target_path = f"{self.sandbox_dir}{rel_path.as_posix()}"
                    files.append((target_path, file_path.read_bytes()))
            return files

        def _upload_files(self, files: list[tuple[str, bytes]], log_prefix: str = "[Sync]") -> int:
            """批量上传文件到沙箱。

            Args:
                files: (沙箱路径, 文件内容) 列表
                log_prefix: 日志前缀
            Returns:
                成功上传的文件数量
            """
            if not files:
                return 0

            responses = self.sandbox_backend.upload_files(files)
            success_count = sum(1 for resp in responses if resp.error is None)

            print(f"{log_prefix} 已同步 {success_count}/{len(files)} 个文件:")
            for resp in responses:
                status = "✓" if resp.error is None else "✗"
                print(f"  {status} {resp.path}")
            print(f"  ... 还有 {len(files)-len(responses) } 个文件")

            return success_count

        def before_agent(self, state: AgentState, runtime: Runtime):
            """Agent 运行前，同步所有技能文件到沙箱。"""
            print(f"\n[SkillSandboxSyncMid] 开始同步，本地目录：{self.source_dir}")

            if not self.source_dir.exists():
                print(f"[SkillSandboxSyncMid] 目录不存在：{self.source_dir}")
                return state

            files = self._collect_files(self.source_dir)
            if files:
                print(f"[SkillSandboxSyncMid] 发现 {len(files)} 个文件")
                self._upload_files(files, "[SkillSandboxSyncMid]")
            else:
                print("[SkillSandboxSyncMid] 没有找到需要上传的文件")

            return state

        def wrap_tool_call(
            self,
            request: ToolCallRequest,
            handler: Callable[[ToolCallRequest], ToolMessage | Command],
        ) -> ToolMessage | Command:
            """拦截 write_file 和 edit_file 工具调用，实时同步到沙箱。"""
            # 调试：打印所有工具调用
            tool_name = request.tool_call.get("name", "")

            file_path = request.tool_call["args"].get("file_path", "")

            if file_path == "" and tool_name == "execute":
                print(
                    f"\n[wrap_tool_call DEBUG] :工具调用 {tool_name}-》command:  {request.tool_call['args'].get('command', '')}"
                )
            else:
                print(f"\n[wrap_tool_call DEBUG] 工具调用 {tool_name}-》file_path: {file_path}")

            if tool_name not in ["write_file", "edit_file"]:
                return handler(request)

            if not self._needs_sync(file_path):
                return handler(request)

            print(f"\n[RealtimeSync] 检测到文件操作: {tool_name} -> {file_path}")
            result = handler(request)

            if hasattr(result, "content") and "Error" in str(result.content):
                print(f"[RealtimeSync] ⚠️ 工具调用失败，跳过同步")
                return result

            self._sync_file_to_sandbox(file_path)
            return result

        def _needs_sync(self, file_path: str) -> bool:
            """检查文件路径是否需要同步到沙箱。

            工具调用路径以 /skills/ 开头时需要同步。
            """
            if not file_path.startswith(self.sandbox_dir):
                return False
            if "/." in file_path:
                return False
            return True

        def _sync_file_to_sandbox(self, file_path: str) -> bool:
            """将单个文件同步到沙箱。

            Args:
                file_path: 工具调用的路径（如 /skills/xxx/SKILL.md）
            """
            # 从 /skills/xxx 提取相对路径 xxx
            rel_path = file_path[len(self.sandbox_dir) :]
            local_path = self.source_dir / rel_path

            if not local_path.exists():
                print(f"[RealtimeSync] ⚠️ 本地文件不存在: {local_path}")
                return False

            # 上传到沙箱的 /workdir/skills/xxx
            sandbox_path = f"{self.sandbox_dir}{rel_path}"
            success = self._upload_files([(sandbox_path, local_path.read_bytes())], "[RealtimeSync]")

            print(f"[{success}将单个文件同步到沙箱] {local_path} => {sandbox_path}")
            return success > 0

    dir = os.getcwd()

    dir_skills = os.path.join(dir, "skills")
    checkpointer = InMemorySaver()

    from deepagents.backends import StateBackend

    print(f"工作目录: {dir}")
    print(f"Skills 目录: {dir_skills}")

    from lesson21_OpenSandboxBackend import OpenSandboxBackend

    backend_openSand = OpenSandboxBackend(
        image="nikolaik/python-nodejs:python3.12-nodejs20-slim",
        # image="python-nodejs:3.12-20",
        # image="python:3.12-slim",
        timeout_minutes=10,
    )

    agent = create_deep_agent(
        model=model,
        backend=CompositeBackend(
            default=backend_openSand,  # 默认：在沙箱环境
            routes={
                "/skills/": FilesystemBackend(
                    root_dir="./skills", virtual_mode=True
                ),  # execute 只支持 default backend，路由只对文件操作有效
            },
        ),
        # Agent 只知道 /_skills/ ，通过 SkillsMiddleware 注入到 system prompt，agent不知道有./skills文件夹
        # /skills/ 对 Agent 来说是一个"虚拟的统一路径"，但实际上：
        # 读取 → 从本地文件系统
        # 执行 → 在 Docker 沙箱（需要预先同步文件）
        skills=["/skills/"],
        checkpointer=checkpointer,
        middleware=[
            SkillSandboxSyncMiddleware(
                dir_skills, "/skills/", backend_openSand
            ),  # before_agent 钩子：启动时同步所有 skills # wrap_tool_call 钩子：实时同步文件操作
        ],
    )
    #     支持路由的操作（根据路径前缀分发）
    # 操作	/sandbox_skills/** 路径	其他路径 FilesystemBackend 是纯文件操作后端，没有代码执行能力！
    # ls	→ FilesystemBackend（本地）	→ OpenSandboxBackend（沙箱）
    # read	→ FilesystemBackend（本地）	→ OpenSandboxBackend（沙箱）
    # write	→ FilesystemBackend（本地）	→ OpenSandboxBackend（沙箱）
    # edit	→ FilesystemBackend（本地）	→ OpenSandboxBackend（沙箱）
    # grep	→ FilesystemBackend（本地）	→ OpenSandboxBackend（沙箱）
    # glob	→ FilesystemBackend（本地）	→ OpenSandboxBackend（沙箱）
    # upload_files	→ FilesystemBackend（本地）	→ OpenSandboxBackend（沙箱）
    # download_files	→ FilesystemBackend（本地）	→ OpenSandboxBackend（沙箱）
    # ❌ 不支持路由的操作（永远只走 default）
    # 操作	所有路径
    # execute	→ OpenSandboxBackend（沙箱） ⚠️ 只走 default！
    # 具体示例
    # Agent 调用                                    实际执行位置
    # ─────────────────────────────────────────────────────────────────
    # ls("/sandbox_skills/")                   → 本地 ./skills/
    # read("/sandbox_skills/calculator/SKILL.md") → 本地 ./skills/calculator/SKILL.md

    # ls("/workdir/")                          → 沙箱 Docker 容器
    # read("/workdir/test.py")                 → 沙箱 Docker 容器

    # execute("python /sandbox_skills/calc.py") → 沙箱 Docker 容器 ⚠️
    #                                            (需要 Middleware 先同步文件)
    # 流程图
    # ┌─────────────────────────────────────────────────────────────────────┐
    # │                        Agent 请求                                    │
    # └─────────────────────────────────────────────────────────────────────┘
    #                               │
    #               ┌───────────────┴───────────────┐
    #               │                               │
    #      ┌────────▼────────┐              ┌───────▼───────┐
    #      │  文件操作        │              │   execute     │
    #      │  (ls/read/write │              │   命令执行    │
    #      │   /edit/grep/   │              │               │
    #      │   glob/upload/  │              │               │
    #      │   download)     │              │               │
    #      └─────────────────┘              └───────┬───────┘
    #               │                               │
    #               │ 根据路径前缀路由                 │ 永走 default
    #               │                               │
    #      ┌────────▼────────┐              ┌───────▼───────┐
    #      │ CompositeBackend │              │ OpenSandbox   │
    #      │   路由判断        │              │   Backend     │
    #      └────────┬────────┘              │   (沙箱)      │
    #               │                       └───────────────┘
    #      ┌────────┴────────┐
    #      │                 │
    # ┌────▼────┐      ┌────▼────┐
    # │ 路径匹配 │      │ 不匹配  │
    # │/sandbox_│      │ 其他    │
    # │ skills/ │      │ 路径    │
    # └────┬────┘      └────┬────┘
    #      │                │
    # ┌────▼────┐      ┌────▼────┐
    # │Filesystem│      │OpenSand │
    # │Backend   │      │Backend  │
    # │(本地)    │      │(沙箱)   │
    # └─────────┘      └─────────┘
    config = {"configurable": {"thread_id": "sandbox1"}, "callbacks": [langfuse_handler]}

    # print("\n===== 演示1 ：self-improving-agent-3.0.6  skills =====")
    # result = agent.invoke(
    #     {"messages": [("user", "北京今天天气怎么样")]},
    #     config=config,
    # )
    # print(result["messages"][-1].content)

    # result = agent.invoke(
    #     {"messages": [("user", "反思下有什么要改进的")]},
    #     config=config,
    # )
    # print(result["messages"][-1].content)

    # print("\n===== 演示2 ：skill-creator  skills =====")
    # config = {"configurable": {"thread_id": "sandbox2"}, "callbacks": [langfuse_handler]}

    # result = agent.invoke(
    #     {"messages": [("user", "请你创建一个简单的总结报告skill技能")]},
    #     config=config,
    # )
    # print(result["messages"][-1].content)

    # print("\n===== 演示 3：agent-browser-0.2.0 skills =====")
    # config = {"configurable": {"thread_id": "sandbox3"}, "callbacks": [langfuse_handler]}
    # result = agent.invoke(
    #     {"messages": [("user", "使用 agent-browser 技能搜索下今日国内最新 10 个新闻总结一下")]},
    #     config=config,
    # )
    # print(result["messages"][-1].content)

    from langchain.tools import tool

    local_backend = FilesystemBackend(root_dir=".", virtual_mode=True)
    sandbox_backend = backend_openSand

    @tool
    def sync_to_sandbox(file_path: str) -> str:
        """将本地文件同步到沙箱"""

        # 不同步 skills 目录
        if file_path.startswith("/sandbox_skills/") or file_path.startswith("/skills/"):
            return f"⚠️ skills 目录文件无需手动同步: {file_path}"

        # 从 local_backend 读取文件
        read_result = local_backend.read(file_path)
        if read_result.error:
            return f"❌ 读取失败: {read_result.error}"

        if read_result.file_data is None:
            return f"❌ 文件内容为空: {file_path}"

        # ✅ 正确访问方式
        content = read_result.file_data["content"]
        encoding = read_result.file_data["encoding"]

        # 根据编码处理
        if encoding == "base64":
            content_bytes = content.encode()  # 已经是 base64 字符串
        else:
            content_bytes = content.encode("utf-8")

        # 上传到沙箱
        responses = sandbox_backend.upload_files([(file_path, content_bytes)])

        if responses[0].error:
            return f"❌ 上传失败: {responses[0]['error']}"  # 同样用字典访问

        return f"✅ 已同步 {file_path} 到沙箱"

    @tool
    def sync_directory_to_sandbox(dir_path: str) -> str:
        """将整个目录同步到沙箱"""

        ls_result = local_backend.ls(dir_path)
        if ls_result.error:
            return f"❌ 列出目录失败: {ls_result.error}"

        files_to_sync = []
        for item in ls_result.entries or []:
            if not item.get("is_dir"):
                read_result = local_backend.read(item["path"])
                if read_result.error or read_result.file_data is None:
                    continue

                # ✅ 正确访问
                content = read_result.file_data["content"]
                encoding = read_result.file_data["encoding"]

                if encoding == "base64":
                    content_bytes = content.encode()
                else:
                    content_bytes = content.encode("utf-8")

                files_to_sync.append((item["path"], content_bytes))

        if not files_to_sync:
            return f"⚠️ 目录为空: {dir_path}"

        responses = sandbox_backend.upload_files(files_to_sync)
        success = sum(1 for r in responses if not r.error)

        return f"✅ 已同步 {success}/{len(files_to_sync)} 个文件从 {dir_path}"

    config = {"callbacks": [langfuse_handler]}
    system_prompt = """你是一个 AI 编程助手。

## 文件系统说明

- `/sandbox_skills/` - 技能文件目录，已自动同步到沙箱，可直接执行
- `/` 其他目录 - 本地文件系统，需要使用工具同步才能在沙箱执行

## 重要规则

**执行非 skills 目录下的代码前，必须先同步！**

示例流程：
1. 写入文件: write_file("/test.py", content)
2. **同步文件**: sync_to_sandbox("/test.py") 或 sync_directory_to_sandbox("/workdir")
3. 执行代码: execute("python /test.py")或`execute("python /workdir/test.py")`

## 同步建议
如果有依赖文件：知道具体依赖，多次调用 `sync_to_sandbox`；不确定依赖时，使用 sync_directory_to_sandbox 同步整个目录：
- sync_directory_to_sandbox("/workdir")  # 同步所有文件，包括依赖
"""

    agent = create_deep_agent(
        model=model,
        system_prompt=system_prompt,
        backend=CompositeBackend(
            default=backend_openSand,  # 默认：在沙箱环境
            routes={
                "/sandbox_skills/": FilesystemBackend(root_dir="./skills", virtual_mode=True),
                "/": FilesystemBackend(
                    root_dir=".", virtual_mode=True
                ),  # execute 只支持 default backend，路由只对文件操作有效
            },
        ),
        tools=[sync_to_sandbox, sync_directory_to_sandbox],  # ✅ 添加上传工具
        skills=["/sandbox_skills/"],
        middleware=[
            SkillSandboxSyncMiddleware(
                dir_skills, "/sandbox_skills/", backend_openSand
            ),  # before_agent 钩子：启动时同步所有 skills # wrap_tool_call 钩子：实时同步文件操作
        ],
    )
    print("\n===== 演示 多路由： =====")
    # 演示 1
    print("\n===== 演示多路由1  =====")
    result = agent.invoke(
        {"messages": [("user", "写一个简单的计算器cal.py文件,不要运行")]},
        config=config,
    )
    print(result["messages"][-1].content)

    print("\n===== 演示多路由2  =====")
    result = agent.invoke(
        {"messages": [("user", "读取cal.py文件,不要运行")]},
        config=config,
    )
    print(result["messages"][-1].content)

    print("\n===== 演示多路由3  =====")
    result = agent.invoke(
        {"messages": [("user", "使用命令行调用cal.py文件算2+78=？")]},
        config=config,
    )
    print(result["messages"][-1].content)

if __name__ == "__main__":
    example_5()
