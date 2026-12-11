"""
Lesson 13 - 示例 4：实时更新 - 中断与恢复
源文件: lesson13_langgraph_streaming.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from dotenv import load_dotenv
import asyncio
load_dotenv()
langfuse_handler = CallbackHandler()
DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"

def get_checkpointer(db_uri: str = DB_URI, max_size: int = 5, setup: bool = True) -> PostgresSaver:
    """
    创建 PostgresSaver 检查点保存器（使用连接池）。

    参数:
        db_uri: 数据库连接字符串
        max_size: 连接池最大连接数
        setup: 是否执行 setup() 创建表结构（首次运行需要）

    返回:
        PostgresSaver 实例

    使用示例:
        checkpointer = get_checkpointer()
        agent = create_agent(model, tools=[...], checkpointer=checkpointer)
    """
    connection_kwargs = {
        "autocommit": True,  # 【必须】关闭隐式事务。因为 setup() 需要执行 CREATE INDEX CONCURRENTLY，该命令不能在事务块内运行
        "prepare_threshold": 0,  # 【推荐】关闭预编译语句。防止连接池在多进程/重启后出现 "Cached plan must not change result type" 报错
        "row_factory": dict_row,  # 【推荐】将查询结果转为字典格式（如 {"thread_id": "xxx"}），方便 LangGraph 底层按字段名读取
    }
    pool = ConnectionPool(
        conninfo=db_uri,
        max_size=max_size,  # 连接池最大连接数。限制并发请求数量，保护数据库连接资源
        kwargs=connection_kwargs,
    )

    checkpointer = PostgresSaver(pool)
    if setup:
        checkpointer.setup()  # 首次运行必须调用，创建 checkpoint 表结构

    return checkpointer

def example_4():
    """
    示例 4：实时更新 - 中断与恢复

    目标：掌握 LangGraph 的中断和恢复机制
    知识点：
      - interrupt_before / interrupt_after
      - 人工审批流程
      - 修改状态后继续执行
    """
    print("\n===== 示例 4：实时更新 - 中断与恢复 =====")

    from langchain.agents import create_agent
    from langchain.tools import tool
    from langchain.messages import ToolMessage

    @tool
    def get_user_email(user_id: str) -> str:
        """
        查询用户邮箱。

        参数:
            user_id: 用户 ID

        返回:
            用户邮箱地址
        """
        email_db = {
            "u001": "zhangsan@example.com",
            "u002": "lisi@example.com",
        }
        return email_db.get(user_id, f"未找到用户 {user_id} 的邮箱")

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 初始化 PostgresSaver 检查点保存器（使用连接池）
    checkpointer = get_checkpointer()

    # 创建带中断的 Agent
    agent = create_agent(
        model=model,
        tools=[get_user_email],
        system_prompt="你是一个客服助手，可以查询用户邮箱。",
        checkpointer=checkpointer,
        interrupt_before=["tools"],
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：interrupt_before=["tools"] 与 create_agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # interrupt_before 参数指定在哪些节点执行前中断。
    #
    # 在 create_agent 中，内部节点名是固定的：
    #   "agent" → 模型调用节点
    #   "tools" → 工具执行节点
    #
    # interrupt_before=["tools"] 的含义：
    #   在工具执行前中断，等待外部干预（如人工审批）。
    #
    # 典型应用场景：
    #   - 敏感操作（发邮件、删数据）前需要人工确认
    #   - 审批流程中需要上级批准
    #   - 高风险操作需要二次验证
    #
    # 中断后的恢复流程：
    #   1. agent.invoke() 执行到工具前中断，状态保存到 checkpoint
    #   2. 检查即将执行的工具和参数（从返回的 messages 中获取）
    #   3. 人工审批：输入 y 继续，输入 n 取消
    #   4. agent.invoke(None, config) 继续执行（传入 None 表示恢复）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 定义配置（包含 thread_id）
    config = {"configurable": {"thread_id": "interrupt-1"}, "callbacks": [langfuse_handler]}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 阶段 1：发送邮件请求，执行到工具前中断
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 阶段 1：发送邮件请求 ---")

    result1 = agent.invoke(
        {"messages": [("user", "查询用户 u001 邮箱'")]},
        config=config,
    )

    # 检查最后一条消息，应该是 AIMessage 包含工具调用意图
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：中断时的状态
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 当 interrupt_before=["tools"] 触发中断时：
    #   - result1['messages'] 的最后一条是 AIMessage
    #   - AIMessage 包含 tool_calls（即将执行的工具调用信息）
    #   - 工具尚未执行，只是模型决定要调用
    #   - 状态已保存到 PostgreSQL checkpoint
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    last_msg = result1["messages"][-1]
    print(f"\n[中断] Agent 已决定执行操作，等待审批...")
    print(f"[状态] 最后消息类型: {type(last_msg).__name__}")

    # 检查是否有工具调用意图
    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
        print("\n[即将执行的工具]:")
        for tool_call in last_msg.tool_calls:
            tool_name = tool_call.get("name", "未知")
            tool_args = tool_call.get("args", {})
            print(f"  - 工具名: {tool_name}")
            print(f"  - 参数: {tool_args}")

            # 特殊处理 send_email 工具，显示详细信息
            if tool_name == "send_email":
                print(f"\n  📧 邮件详情:")
                print(f"     收件人: {tool_args.get('recipient', '未知')}")
                print(f"     主题: {tool_args.get('subject', '未知')}")
                print(f"     正文: {tool_args.get('body', '未知')[:50]}...")
    else:
        print("[警告] 没有检测到工具调用意图")
        print(f"[消息内容] {last_msg.content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 阶段 2：人工审批
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 阶段 2：人工审批 ---")
    print("系统: 以上操作即将执行，请确认是否继续...")

    # 等待用户输入
    user_input = input("请输入 y 确认执行，输入 n 取消: ").strip().lower()

    if user_input == "y":
        print("\n[审批结果] ✓ 已确认，继续执行...")

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 阶段 3：继续执行（传入 None 表示恢复中断的状态）
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 关键点：agent.invoke(None, config)
        #   - None 表示不添加新消息，只恢复中断的状态
        #   - config 必须与之前相同（相同的 thread_id）
        #   - Agent 从 checkpoint 恢复，继续执行 tools 节点
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        print("\n--- 阶段 3：继续执行 ---")
        result2 = agent.invoke(None, config=config)

        # 打印最终结果
        final_msg = result2["messages"][-1]
        print(f"\n[执行完成] 最终消息类型: {type(final_msg).__name__}")
        print(f"[AI 回复] {final_msg.content}")

        # 查看完整的消息历史
        print("\n--- 完整对话历史 ---")
        for i, msg in enumerate(result2["messages"]):
            msg_type = msg.type if hasattr(msg, "type") else type(msg).__name__
            if hasattr(msg, "content"):
                content_preview = msg.content[:80] if msg.content else "(空)"
            else:
                content_preview = str(msg)[:80]
            # 如果是 AIMessage 且有 tool_calls，显示工具调用信息
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                tools_info = [tc["name"] for tc in msg.tool_calls]
                print(f"  [{i+1}] {msg_type}: {content_preview} [工具调用: {tools_info}]")
            else:
                print(f"  [{i+1}] {msg_type}: {content_preview}")

    elif user_input == "n":
        print("\n[审批结果] ✗ 已取消，操作未执行")
        print("[说明] 状态仍保存在 checkpoint 中，可以稍后恢复")

        # 可选：显示如何手动修改状态或清除
        print("\n--- 当前保存的状态 ---")
        state = agent.get_state(config)
        print(f"当前对话消息数: {len(state.values.get('messages', []))}")
        print(f"下一步将执行: {state.next}")

    else:
        print(f"\n[审批结果] 无效输入 '{user_input}'，操作未执行")

if __name__ == "__main__":
    example_4()
