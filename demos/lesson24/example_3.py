"""
Lesson 24 - 示例 3：interrupt_on 人类介入机制
源文件: lesson24_deepagents_memory.py (example_3)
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

def example_3():
    """
    示例 3：interrupt_on 人类介入机制

    目标：掌握 HITL 配置和中断处理流程
    知识点：
      - interrupt_on 字典配置
      - 三种决策类型：approve / edit / reject
      - 中断处理流程
      - 多工具调用批量中断
      - Checkpointer 是必需的
    """
    print("\n===== 示例 3：interrupt_on 人类介入机制 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 核心概念：什么是 Human-in-the-Loop (HITL)？
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # HITL 使 Agent 在执行敏感工具前等待人类审批
    #
    # 工作原理：
    #   1. Agent 调用配置了 interrupt_on 的工具
    #   2. 执行暂停，返回控制给调用者
    #   3. 调用者检查中断信息，展示给用户
    #   4. 用户做决定：approve / edit / reject
    #   5. 调用者用 Command(resume={...}) 恢复执行
    #
    # 流程图：
    #   Agent → 检查：需要中断？
    #     ├── 否 → 执行工具 → 继续
    #     └── 是 → 暂停 → 等待人类决定
    #         ├── approve → 按原参数执行
    #         ├── edit    → 修改参数后执行
    #         └── reject  → 跳过执行
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Checkpointer 是 HITL 的必需组件
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 原因：中断和恢复之间需要持久化 Agent 状态
    # 没有 checkpointer，Agent 无法记住中断前的状态
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    checkpointer = InMemorySaver()

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # interrupt_on 配置语法
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # interrupt_on 参数接受字典，映射工具名到中断配置：
    #
    # | 配置值                               | 含义                          |
    # |--------------------------------------|-------------------------------|
    # | True                                 | 启用中断，默认行为（三选一）    |
    # | False                                | 禁用中断                      |
    # | {"allowed_decisions": [...]}         | 自定义可用决策类型             |
    #
    # allowed_decisions 选项：
    #   "approve" - 按原参数执行
    #   "edit"    - 修改参数后执行
    #   "reject"  - 跳过执行
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #     决策类型	作用	decisions 元素格式
    # 批准 (approve)	按原参数执行工具调用	{ "type": "approve" }
    # 拒绝 (reject)	跳过该工具调用，Agent 会得到拒绝消息	{ "type": "reject", "message": "拒绝原因" }
    # 编辑 (edit)	修改工具名称或参数后再执行	{ "type": "edit", "edited_action": { "name": "修改后的工具名", "args": {...} } }

    agent = create_deep_agent(
        model=model,
        tools=[send_email, delete_file, read_file_tool],
        interrupt_on={
            "delete_file": {"allowed_decisions": ["approve", "reject"]},  # 不允许编辑
            "send_email": True,  # 默认：approve, edit, reject 都可用
            "read_file_tool": False,  # 读取文件无需审批
        },
        checkpointer=checkpointer,  # HITL 必需！
        #         system_prompt="""你是一个需要人类审批的助手。
        # 执行敏感操作前，等待人类确认。
        # 可用工具：
        # - send_email: 发送邮件（需要审批）
        # - delete_file: 删除文件（需要审批）
        # - read_file_tool: 读取文件（无需审批）""",
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试 1：单工具中断 - 审批删除
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 测试 1：单工具中断 - 删除文件审批 ---")
    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "callbacks": [langfuse_handler]}

    result = agent.invoke(
        {"messages": [{"role": "user", "content": "删除文件 temp.txt"}]},
        config=config,
        version="v2",  # v2 版本支持 interrupt_on
    )

    # 检查是否被中断
    if result.interrupts:
        print(f"⚠️  执行被中断，等待人类审批...{result}")
        interrupt_value = result.interrupts[0].value
        print(f"⚠️  审批详情...{interrupt_value}")
        action_requests = interrupt_value["action_requests"]
        review_configs = interrupt_value["review_configs"]

        # 创建工具名到审批配置的映射
        config_map = {cfg["action_name"]: cfg for cfg in review_configs}

        # 展示待审批操作
        for action in action_requests:
            review_config = config_map[action["name"]]
            print(f"\n  工具: {action['name']}")
            print(f"  参数: {action['args']}")
            print(f"  可用决策: {review_config['allowed_decisions']}")

        confirm = input("是否批准？(y/n, 默认 y): ").strip().lower()
        approved = confirm == "" or confirm == "y"
        if approved:
            print("✅ 用户决定：通过")
            # 用户决定：批准删除
            decisions = [{"type": "approve"}]
        else:
            print("❌ 用户决定：拒绝")
            decisions = [{"type": "reject"}]

        # 恢复执行（必须用相同的 config！）
        print("\n--- 恢复执行（批准删除）---")
        result = agent.invoke(
            Command(resume={"decisions": decisions}),
            config=config,
            version="v2",
        )

    print(f"最终结果: {result['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试 2：多工具批量中断
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 当 Agent 调用多个需要审批的工具时，
    # 所有中断会批量合并在一个中断中
    # 必须按 action_requests 的顺序提供决策
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 测试 2：多工具批量中断 ---")
    config2 = {"configurable": {"thread_id": str(uuid.uuid4())}, "callbacks": [langfuse_handler]}

    result2 = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": """请依次执行以下操作：
1. 删除文件 old_backup.txt
2. 发送邮件给 admin@example.com，主题"系统通知"，正文"系统维护中"
""",
                }
            ]
        },
        config=config2,
        version="v2",
    )

    if result2.interrupts:
        print("⚠️  执行被中断，多个操作等待审批...")
        interrupt_value = result2.interrupts[0].value
        action_requests = interrupt_value["action_requests"]

        print(f"\n  待审批操作数: {len(action_requests)}：{action_requests}")
        for i, action in enumerate(action_requests):
            print(f"  [{i+1}] {action['name']}: {action['args']}")

        # 按顺序提供决策：批准删除，拒绝发邮件
        decisions = [
            {"type": "approve"},  # 第一个工具：删除文件 → 批准
            {"type": "reject"},  # 第二个工具：发送邮件 → 拒绝
        ]

        print("\n--- 恢复执行（批量决策）---")
        result2 = agent.invoke(
            Command(resume={"decisions": decisions}),
            config=config2,
            version="v2",
        )

    print(f"最终结果: {result2['messages'][-1].content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试 3：编辑工具参数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 当 "edit" 在 allowed_decisions 中时，
    # 可以修改工具参数后再执行
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 测试 3：编辑工具参数 ---")
    config3 = {"configurable": {"thread_id": str(uuid.uuid4())}, "callbacks": [langfuse_handler]}

    result3 = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "发送邮件给 everyone@company.com，主题“重要通知”，正文“今天下午 3 点开会”",
                }
            ]
        },
        config=config3,
        version="v2",
    )

    if result3.interrupts:
        print("⚠️  执行被中断，等待审批...")
        interrupt_value = result3.interrupts[0].value
        action_request = interrupt_value["action_requests"][0]

        print(f"\n  原始参数: {action_request['args']}")
        print("  用户决定：编辑收件人为 team@company.com")

        # 编辑参数
        decisions = [
            {
                "type": "edit",
                "edited_action": {
                    "name": action_request["name"],  # 必须包含工具名
                    "args": {
                        "to": "team@company.com",  # 修改收件人
                        "subject": action_request["args"]["subject"],
                        "body": action_request["args"]["body"],
                    },
                },
            }
        ]

        print("\n--- 恢复执行（编辑后批准）---")
        result3 = agent.invoke(
            Command(resume={"decisions": decisions}),
            config=config3,
            version="v2",
        )

    print(f"最终结果: {result3['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
