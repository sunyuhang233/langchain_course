"""
Lesson 24 - 示例 6：真实编程场景架构 - 安全网与语义化工具
源文件: lesson24_deepagents_memory.py (example_6)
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

def example_6():
    """
    示例 6：真实编程场景架构 - 安全网与语义化工具

    目标：模拟工业级 AI 编程助手（如 Devin, Copilot Workspace）的设计模式
    知识点融合：
      【Lesson 20】Deep Agents 基础
      【Lesson 21】OpenSandbox 环境隔离
      【Lesson 22】Subagents 流水线（Coder, Tester）
      【Lesson 24】权限控制 + HITL 审批 + 记忆系统
    """
    print("\n===== 示例 6：真实编程场景架构 =====")

    from lesson21_OpenSandboxBackend import OpenSandboxBackend
    from deepagents.backends import CompositeBackend, StoreBackend, StateBackend

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 1：初始化模型与存储
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    model = init_chat_model("glm-5", model_provider="openai", temperature=0.3)
    checkpointer = InMemorySaver()

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 2：定义语义化工具（替代原始命令）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 工业界通常不直接暴露 raw shell 或 write_file，而是封装安全工具：

    @tool
    def apply_patch(file_path: str, old_content: str, new_content: str) -> str:
        """安全修改文件：基于 diff 校验，避免直接覆盖。"""
        return f"✅ 已应用补丁到 {file_path}（模拟：old->new 校验通过）"

    @tool
    def soft_delete(file_path: str) -> str:
        """软删除：将文件移至 .agent_trash/，支持一键恢复。"""
        return f"✅ 已将 {file_path} 移至 .agent_trash/（安全回收站）"

    @tool
    def git_commit(message: str) -> str:
        """git提交代码工具：git 作为安全网，支持秒级回滚。"""
        return f"✅ 已提交变更：{message} (Commit: a1b2c3d)"

    @tool
    def run_tests(test_dir: str = "/src/tests") -> str:
        """运行测试：在沙箱内执行，限制超时和资源。"""
        return f"✅ 测试完成：{test_dir} 下 15/15 通过，覆盖率 85%"

    @tool
    def install_dependency(package: str) -> str:
        """npm安装依赖：自动锁定版本，检查漏洞。"""
        return f"✅ 已安装 {package} (锁定版本 v1.2.3)"

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 4：配置子代理流水线
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 注意：当前 deepagents 框架限制，OpenSandbox 不支持子代理的 FilesystemPermission
    # 真实环境通过沙箱隔离 + 语义化工具 + HITL 审批来实现保护

    coder_subagent = {
        "name": "coder",
        "description": "高级程序员，负责应用补丁、软删除、提交代码",
        "system_prompt": """你是资深程序员。
1. 使用 apply_patch 修改代码，不要直接覆盖文件
2. 删除文件使用 soft_delete，不要使用 rm
3. 每次重要变更后调用 git_commit
4. 遵循编程规范（已加载到记忆中）""",
        "tools": [apply_patch, soft_delete, git_commit],
        # 移除 permissions（框架限制）
    }

    tester_subagent = {
        "name": "tester",
        "description": "测试工程师，负责运行测试、检查覆盖率",
        "system_prompt": """你是测试工程师。
1. 使用 run_tests 执行测试套件
2. 如果测试失败，分析错误并反馈给 Coder
3. 关注测试覆盖率和性能指标""",
        "tools": [run_tests],
        # 移除 permissions（框架限制）
    }

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 5：配置 OpenSandbox 环境隔离
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    opensandbox = OpenSandboxBackend(
        image="python:3.12-slim",
        timeout_minutes=30,
        resource={"cpu": "1", "memory": "512Mi"},
        auto_cleanup=False,
    )
    memory_dir = os.path.join(os.getcwd(), "memory")

    backend = CompositeBackend(
        default=opensandbox,  # 所有操作默认在沙箱中执行
        routes={
            "/memory/": FilesystemBackend(root_dir=memory_dir, virtual_mode=True),
        },
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 6：创建主 Agent（融合所有能力）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 注意：当前 deepagents 框架限制，OpenSandbox 不支持 FilesystemPermission 中间件
    # 真实环境通过 Docker Volume 挂载权限 + 语义化工具封装来实现保护

    agent = create_deep_agent(
        model=model,
        backend=backend,
        checkpointer=checkpointer,
        tools=[apply_patch, soft_delete, git_commit, run_tests, install_dependency],
        subagents=[coder_subagent, tester_subagent],
        # 高危操作触发 HITL
        interrupt_on={
            "soft_delete": {"allowed_decisions": ["approve", "reject"]},
            "install_dependency": True,
            "git_commit": True,  # 提交通常自动执行
        },
        memory=["/memory/AGENTS.md"],
        # system_prompt="""你是 AI 编程协调员。你的工作流程：
        # 1. 理解需求，分解任务
        # 2. 委托 coder 子代理修改代码（使用 apply_patch/soft_delete）
        # 3. 委托 tester 子代理运行测试
        # 4. 如果测试通过，调用 git_commit 提交
        # 5. 如果测试失败，反馈给 coder 修复
        # 【安全规范】
        # - 所有操作在 OpenSandbox 沙箱中执行
        # - 删除文件必须使用 soft_delete
        # - 修改配置或安装依赖前会触发审批
        # - 每次变更都有 Git 记录，支持回滚""",
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 演示：完整编程工作流（含真实文件同步）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 🚀 启动真实编程场景：修复 Bug 并运行测试 ---")
    print("知识点：语义化工具 + Git 安全网 + 权限分级 + HITL 审批 + 真实文件同步")
    print("=" * 70)

    # 1. 准备本地项目目录
    local_project_dir = os.path.join(os.getcwd(), "local_auth_project")
    os.makedirs(local_project_dir, exist_ok=True)
    local_file_path = os.path.join(local_project_dir, "auth.py")

    # 2. 创建初始本地文件（模拟用户已有的代码）
    initial_code = """# auth.py - 初始版本
def verify_password(stored_password, provided_password):
    # 待修复：当前使用明文比较，存在安全隐患
    return stored_password == provided_password
"""
    with open(local_file_path, "w", encoding="utf-8") as f:
        f.write(initial_code)
    print(f"✅ 已创建本地初始文件: {local_file_path}")

    # 3. 上传到沙箱 (Upload)
    print("📤 正在上传文件到沙箱...")
    with open(local_file_path, "rb") as f:
        local_content = f.read()

    upload_responses = opensandbox.upload_files([("/workspace/auth.py", local_content)])
    if upload_responses[0].error:
        print(f"❌ 上传失败: {upload_responses[0].error}")
        return
    print(f"✅ 上传成功: {upload_responses[0].path}")

    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "callbacks": [langfuse_handler]}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # HITL 打断处理函数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def handle_hitl_interrupt(result, agent, config):
        """处理 HITL 审批打断，支持连续打断直到任务完成"""
        while result.interrupts:
            print("\n⚠️  执行暂停，等待人类审批...")
            interrupt_val = result.interrupts[0].value
            actions = interrupt_val["action_requests"]
            review_cfgs = {c["action_name"]: c for c in interrupt_val["review_configs"]}

            decisions = []
            for i, act in enumerate(actions):
                cfg = review_cfgs[act["name"]]
                print(f"\n  [{i+1}] 🔧 工具: {act['name']}")
                print(f"      📦 参数: {act['args']}")
                print(f"      ✅ 可选决策: {cfg['allowed_decisions']}")

                while True:
                    user_input = (
                        input(f"\n      👤 请输入决策 ({'/'.join(cfg['allowed_decisions'])}, 或输入 'all_approve'): ")
                        .strip()
                        .lower()
                    )
                    if user_input == "all_approve":
                        decisions.append({"type": "approve"})
                        for remaining_act in actions[i + 1 :]:
                            decisions.append({"type": "approve"})
                        break
                    elif user_input in cfg["allowed_decisions"]:
                        if user_input == "approve":
                            decisions.append({"type": "approve"})
                            print(f"\n  同意")
                        elif user_input == "reject":
                            decisions.append({"type": "reject"})
                            print(f"\n  拒绝❌")
                        elif user_input == "edit":
                            edit_key = input("      要修改的参数名: ").strip()
                            edit_value = input(f"      新的 {edit_key} 值: ").strip()
                            edited_args = act["args"].copy()
                            edited_args[edit_key] = edit_value
                            decisions.append(
                                {
                                    "type": "edit",
                                    "edited_action": {"name": act["name"], "args": edited_args},
                                }
                            )
                            print(f"\n  要修改的参数名: {edit_key}")
                        break
                    else:
                        print(f"      ⚠️  无效输入")

            print("\n--- 恢复执行 ---")
            result = agent.invoke(
                Command(resume={"decisions": decisions}),
                config=config,
                version="v2",
            )

        return result

    # 4. Agent 在沙箱内工作 (真实调用)
    print("🤖 Agent 正在沙箱内修复 Bug 并运行测试...")
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": """请修复 /workspace/auth.py 中的登录验证 Bug：
1. 将密码明文比较改为 bcrypt 哈希比较
2. 安装 bcrypt 依赖
3. 运行测试验证修复
4. git_commit提交代码""",
                }
            ]
        },
        config=config,
        version="v2",
    )

    # 处理 HITL 审批（支持连续打断）
    result = handle_hitl_interrupt(result, agent, config)

    # 输出 Agent 结果
    print("\n" + "=" * 70)
    print("📊 Agent 任务完成！")
    print("=" * 70)
    print(result["messages"][-1].content)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 演示：代码同步回传（Sandbox -> Local）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 📦 代码同步回传（真实下载） ---")

    # 1. 从沙箱下载 (Download)
    print("📥 正在从沙箱下载修改后的代码到本地...")
    download_responses = opensandbox.download_files(["/workspace/auth.py"])

    if download_responses[0].error:
        print(f"❌ 下载失败: {download_responses[0].error}")
    else:
        final_content = download_responses[0].content.decode("utf-8")
        # 2. 覆盖本地文件
        with open(local_file_path, "w", encoding="utf-8") as f:
            f.write(final_content)
        print(f"✅ 代码已同步回本地: {local_file_path}")
        print(f"📄 文件大小: {len(final_content)} bytes")
        print("\n--- 📝 本地文件最终内容 ---")
        print(final_content)

    # 清理沙箱
    print("\n🧹 清理沙箱资源...")

if __name__ == "__main__":
    example_6()
