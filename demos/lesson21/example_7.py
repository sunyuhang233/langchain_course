"""
Lesson 21 - 示例 7：OpenSandboxBackend 本地沙箱
源文件: lesson21_deepagents_backends.py (example_7)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
import os
import json
import asyncio
from datetime import timedelta
from typing import Optional
from deepagents import create_deep_agent
from deepagents.backends import (
    StateBackend,
    FilesystemBackend,
    LocalShellBackend,
    StoreBackend,
    CompositeBackend,
)
from langgraph.store.memory import InMemoryStore
load_dotenv()
langfuse_handler = CallbackHandler()

def example_7():
    """
    示例 7：OpenSandboxBackend 本地沙箱
    """
    print("\n===== 示例 7：OpenSandboxBackend 本地沙箱 =====")

    from opensandbox import Sandbox
    from opensandbox.config import ConnectionConfig

    from deepagents.backends.sandbox import BaseSandbox
    from deepagents.backends.protocol import ExecuteResponse, FileDownloadResponse, FileUploadResponse

    class OpenSandboxBackend(BaseSandbox):
        """
        OpenSandbox 沙箱后端适配器 - 使用 OpenSandbox SDK 原生 API

        特性：
          ✓ 使用 OpenSandbox SDK 原生 API
          ✓ 容器级隔离：每个 sandbox 运行在独立的 Docker 容器中
          ✓ 资源限制：可配置 CPU/内存限制
          ✓ 自动清理：sandbox 使用完毕后自动销毁
        """

        def __init__(
            self,
            image: str = "python:3.12-slim",
            timeout_minutes: int = 30,
            resource: Optional[dict] = None,
            env: Optional[dict] = None,
            auto_cleanup: bool = True,
            domain: str = "localhost:8082",
            protocol: str = "http",
            api_key: Optional[str] = None,
        ):

            self.image = image
            self.timeout = timedelta(minutes=timeout_minutes)
            self.resource = resource or {"cpu": "1", "memory": "512Mi"}
            self.env = env or {}
            self.auto_cleanup = auto_cleanup

            self._sandbox: Optional[Sandbox] = None
            self._sandbox_id: Optional[str] = None
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)

            self._connection_config = ConnectionConfig(
                domain=domain,
                protocol=protocol,
                api_key=api_key,
            )

        @property
        def id(self) -> str:
            return self._sandbox_id or "not-initialized"

        def _run_async(self, coro):
            return self._loop.run_until_complete(coro)

        def _ensure_sandbox(self) -> Sandbox:
            if self._sandbox is None:
                print(f"[OpenSandbox] 创建 sandbox: image={self.image}")
                self._sandbox = self._run_async(
                    Sandbox.create(
                        self.image,
                        timeout=self.timeout,
                        resource=self.resource,
                        env=self.env,
                        connection_config=self._connection_config,
                    )
                )
                self._sandbox_id = self._sandbox.id
                print(f"[OpenSandbox] Sandbox 已创建：{self._sandbox_id}")
            return self._sandbox

        def execute(self, command: str, *, timeout: Optional[int] = None) -> ExecuteResponse:
            sandbox = self._ensure_sandbox()

            async def _run():
                execution = await sandbox.commands.run(command)
                stdout = "".join(log.text for log in execution.logs.stdout)
                stderr = "".join(log.text for log in execution.logs.stderr)
                return ExecuteResponse(output=stdout + stderr, exit_code=execution.exit_code)

            try:
                return self._run_async(_run())
            except Exception as e:
                return ExecuteResponse(output=f"[执行错误] {type(e).__name__}: {str(e)}", exit_code=-1)

        async def aexecute(self, command: str, *, timeout: Optional[int] = None) -> ExecuteResponse:
            sandbox = self._ensure_sandbox()
            execution = await sandbox.commands.run(command)
            stdout = "".join(log.text for log in execution.logs.stdout)
            stderr = "".join(log.text for log in execution.logs.stderr)
            return ExecuteResponse(output=stdout + stderr, exit_code=execution.exit_code)

        def upload_files(self, files: list[tuple[str, bytes]]) -> list[FileUploadResponse]:
            sandbox = self._ensure_sandbox()

            async def _upload():
                responses = []
                for path, content in files:
                    try:
                        await sandbox.files.write_file(path, content)
                        responses.append(FileUploadResponse(path=path, error=None))
                    except Exception as e:
                        responses.append(FileUploadResponse(path=path, error=str(e)))
                return responses

            return self._run_async(_upload())

        async def aupload_files(self, files: list[tuple[str, bytes]]) -> list[FileUploadResponse]:
            responses = []
            for path, content in files:
                try:
                    await self._sandbox.files.write_file(path, content)
                    responses.append(FileUploadResponse(path=path, error=None))
                except Exception as e:
                    responses.append(FileUploadResponse(path=path, error=str(e)))
            return responses

        def download_files(self, paths: list[str]) -> list[FileDownloadResponse]:
            sandbox = self._ensure_sandbox()

            async def _download():
                responses = []
                for path in paths:
                    try:
                        content = await sandbox.files.read_file(path)
                        responses.append(FileDownloadResponse(path=path, content=content.encode("utf-8")))
                    except Exception as e:
                        responses.append(
                            FileDownloadResponse(
                                path=path,
                                content=None,
                                error="file_not_found" if "not found" in str(e).lower() else str(e),
                            )
                        )
                return responses

            return self._run_async(_download())

        async def adownload_files(self, paths: list[str]) -> list[FileDownloadResponse]:
            responses = []
            for path in paths:
                try:
                    content = await self._sandbox.files.read_file(path)
                    responses.append(FileDownloadResponse(path=path, content=content.encode("utf-8")))
                except Exception as e:
                    responses.append(
                        FileDownloadResponse(
                            path=path, content=None, error="file_not_found" if "not found" in str(e).lower() else str(e)
                        )
                    )
            return responses

        def close(self):
            if self._sandbox and self.auto_cleanup:
                print(f"[OpenSandbox] 清理 sandbox: {self._sandbox_id}")
                self._run_async(self._sandbox.kill())
                self._sandbox = None
                self._sandbox_id = None

        def __del__(self):
            self.close()

    backend = OpenSandboxBackend(
        image="python:3.12-slim",
        timeout_minutes=10,
    )

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_deep_agent(
        model=model,
        backend=backend,
        system_prompt="你是一个文件管理助手，在 OpenSandbox 容器中操作文件。",
    )

    config = {"configurable": {"thread_id": "opensandbox-008"}, "callbacks": [langfuse_handler]}

    print("\n--- 任务 1：创建 Python 脚本 ---")
    result = agent.invoke(
        {"messages": [("user", "在 /workspace 目录下创建 hello.py，内容是打印 'Hello from OpenSandbox!'")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

    print("\n--- 任务 2：运行脚本 ---")
    result = agent.invoke(
        {"messages": [("user", "运行 /workspace/hello.py")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

    print("\n--- 任务 3：列出 /workspace 目录 ---")
    result = agent.invoke(
        {"messages": [("user", "列出 /workspace 目录下的所有文件")]},
        config=config,
    )
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_7()
