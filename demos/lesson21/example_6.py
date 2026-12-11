"""
Lesson 21 - 示例 6：基于 Docker 容器的沙箱实现
源文件: lesson21_deepagents_backends.py (example_6)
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

def example_6():
    """
    示例 6：基于 Docker 容器的沙箱实现
    """
    print("\n===== 示例6: 基于 Docker 容器的沙箱实现 =====")
    import docker
    import io
    import tarfile
    from typing import List
    from deepagents.backends.sandbox import BaseSandbox
    from deepagents.backends.protocol import ExecuteResponse, FileDownloadResponse, FileUploadResponse

    class DockerSandbox(BaseSandbox):
        """基于 Docker 容器的沙箱实现，支持完整的文件上传和下载功能。"""

        def __init__(
            self,
            image: str = "ubuntu:22.04",
            *,
            timeout: int = 120,
            memory_limit: str = "512m",
            cpu_quota: int = 50000,
            working_dir: str = "/workspace",
            name: str = "deep-docker",
        ) -> None:
            self.client = docker.from_env()
            self.image = image
            self.timeout = timeout
            self.memory_limit = memory_limit
            self.cpu_quota = cpu_quota
            self.working_dir = working_dir
            self.name = name
            self._container = None
            # 新增: 用于存放需要清理的临时文件

        @property
        def id(self) -> str:
            """返回沙箱的唯一标识符。"""
            if self._container:
                return self._container.id
            # 如果容器尚未创建，返回一个虚拟ID
            return "sandbox-not-initialized"

        def _ensure_container(self) -> docker.models.containers.Container:
            """确保容器已启动"""
            if self._container is None:
                # 先清理同名旧容器
                try:
                    old_container = self.client.containers.get(self.name)
                    old_container.stop()
                    old_container.remove()
                    print(f"清理同名旧容器{self.name}")
                except:
                    pass

                self._container = self.client.containers.run(
                    self.image,
                    command="sleep infinity",
                    detach=True,
                    name=self.name,
                    mem_limit=self.memory_limit,
                    cpu_quota=self.cpu_quota,
                    working_dir=self.working_dir,
                )
                print(f"[DockerSandbox] 容器已启动 - 名称：{self.name}, ID: {self._container.id[:12]}")
            return self._container

        def execute(
            self,
            command: str,
            *,
            timeout: int | None = None,
        ) -> ExecuteResponse:
            """在 Docker 容器中执行命令（使用 threading 实现超时控制，限制在 working_dir 内）"""
            import threading

            container = self._ensure_container()
            effective_timeout = timeout or self.timeout

            # 限制命令只能在 working_dir 内执行
            safe_command = f"cd {self.working_dir} && {command}"

            result = {"output": None, "exit_code": None, "error": None}

            def _run():
                try:
                    exec_instance = container.exec_run(
                        cmd=["sh", "-c", safe_command],
                        demux=False,
                        detach=False,
                    )
                    result["output"] = exec_instance.output
                    result["exit_code"] = exec_instance.exit_code
                except Exception as e:
                    result["error"] = e

            thread = threading.Thread(target=_run)
            thread.start()
            thread.join(timeout=effective_timeout)

            if thread.is_alive():
                # 超时处理：无法强制停止 exec，但返回超时错误
                return ExecuteResponse(
                    output=f"Command timed out after {effective_timeout} seconds",
                    exit_code=124,
                    truncated=True,
                )

            if result["error"]:
                return ExecuteResponse(
                    output=f"Error: {result['error']!s}",
                    exit_code=1,
                    truncated=False,
                )

            return ExecuteResponse(
                output=result["output"].decode("utf-8") if result["output"] else "<no output>",
                exit_code=result["exit_code"],
                truncated=False,
            )

        def upload_files(self, files: List[tuple[str, bytes]]) -> List[FileUploadResponse]:
            """将文件上传到沙箱中的 working_dir 目录内。

            Args:
                files: (文件路径，文件内容 bytes) 的元组列表。路径会被限制在 working_dir 内。

            Returns:
                FileUploadResponse 对象列表，包含上传结果。
            """
            container = self._ensure_container()
            results = []

            for path, content in files:
                # 获取文件名，忽略路径（强制限制在 working_dir 内）
                filename = os.path.basename(path)
                # 构建在 working_dir 内的完整路径（去掉开头的 /）
                safe_path = f"{self.working_dir.lstrip('/')}/{filename}".lstrip("/")

                # 确保目标目录存在
                container.exec_run(f"mkdir -p {self.working_dir}")

                # 创建 tar 归档上传文件
                tar_stream = io.BytesIO()
                with tarfile.open(fileobj=tar_stream, mode="w") as tar:
                    tarinfo = tarfile.TarInfo(name=safe_path)
                    tarinfo.size = len(content)
                    tar.addfile(tarinfo, io.BytesIO(content))
                tar_stream.seek(0)

                try:
                    container.put_archive("/", tar_stream)
                    results.append(FileUploadResponse(path=f"{self.working_dir}/{filename}"))
                except Exception as e:
                    results.append(FileUploadResponse(path=f"{self.working_dir}/{filename}", error="permission_denied"))

            return results

        def download_files(self, paths: List[str]) -> List[FileDownloadResponse]:
            """从沙箱中的 working_dir 目录内下载文件。

            Args:
                paths: 沙箱中文件的路径列表。路径会被限制在 working_dir 内。

            Returns:
                FileDownloadResponse 对象列表，包含下载结果。
            """
            container = self._ensure_container()
            results = []

            for path in paths:
                # 获取文件名，忽略路径（强制限制在 working_dir 内）
                filename = os.path.basename(path).lstrip("/")
                # 构建在 working_dir 内的完整路径
                safe_path = f"{self.working_dir.lstrip('/')}/{filename}".lstrip("/")

                try:
                    bits, stat = container.get_archive(safe_path)
                    # 读取 tar 归档内容
                    tar_stream = io.BytesIO()
                    for chunk in bits:
                        tar_stream.write(chunk)
                    tar_stream.seek(0)

                    with tarfile.open(fileobj=tar_stream, mode="r") as tar:
                        members = tar.getmembers()
                        if members:
                            member = members[0]
                            content = tar.extractfile(member).read()
                            results.append(FileDownloadResponse(path=f"{self.working_dir}/{filename}", content=content))
                        else:
                            results.append(
                                FileDownloadResponse(path=f"{self.working_dir}/{filename}", error="file_not_found")
                            )
                except Exception as e:
                    results.append(FileDownloadResponse(path=f"{self.working_dir}/{filename}", error="file_not_found"))

            return results

        def cleanup(self) -> None:
            """清理容器资源"""
            if self._container:
                print(f"[DockerSandbox] 清理容器 - 名称：{self.name}, ID: {self._container.id[:12]}")
                try:
                    self._container.stop()
                except:
                    pass
                try:
                    self._container.remove()
                except:
                    pass
                self._container = None

    from deepagents import create_deep_agent

    # 创建 Docker 沙箱实例
    sandbox = DockerSandbox(
        image="python:3.11-slim",  # 如果需要执行 Python 脚本
        name="deep-docker",
        working_dir="/workspace",
    )

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)
    # 创建使用沙箱的 Agent
    agent = create_deep_agent(
        model=model,
        backend=sandbox,
        system_prompt="你是一个安全的编程助手，在 Docker 容器中执行代码。",
    )

    config = {"configurable": {"thread_id": "docker-sandbox-ex2"}, "callbacks": [langfuse_handler]}

    print("\n--- 步骤 1：创建文件 ---")
    result = agent.invoke(
        {"messages": [("user", "创建一个文件 hello.py，内容是打印 'hello from Docker Sandbox!'")]},
        config=config,
    )
    print(f"AI 响应:\n{result['messages'][-1].content[:300]}...")
    print("\n--- 步骤 2：ls ---")
    result = agent.invoke(
        {"messages": [("user", "列出所有文件")]},
        config=config,
    )
    print(f"AI 响应:\n{result['messages'][-1].content}")

    print("\n--- 步骤 3：运行脚本 ---")
    result = agent.invoke(
        {"messages": [("user", "运行 hello.py 脚本")]},
        config=config,
    )
    print(f"AI 响应:\n{result['messages'][-1].content}")

if __name__ == "__main__":
    example_6()
