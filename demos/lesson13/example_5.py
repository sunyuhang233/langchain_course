"""
Lesson 13 - 示例 5：检查点持久化 - 程序重启后恢复
源文件: lesson13_langgraph_streaming.py (example_5)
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

def start_new_conversation(agent, config):
    """开始新对话，演示中断后重启恢复"""
    from langfuse.langchain import CallbackHandler

    print("\n--- 新对话：转账请求 ---")
    print("用户: 给用户 u002 转账 500 元")

    result1 = agent.invoke(
        {"messages": [("user", "给用户 u002 转账 500 元")]},
        config=config,
    )

    last_msg = result1["messages"][-1]
    print(f"\n[中断] Agent 已决定执行操作，等待审批...")

    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
        print("\n[即将执行的工具]:")
        for tool_call in last_msg.tool_calls:
            tool_name = tool_call.get("name", "未知")
            tool_args = tool_call.get("args", {})
            print(f"  - 工具: {tool_name}")
            print(f"  - 参数: {tool_args}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 演示：此时不等待用户输入，而是告诉用户可以关闭程序
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n" + "=" * 60)
    print("【演示场景】")
    print("现在程序已中断，状态保存在 PostgreSQL checkpoint 中。")
    print("你可以：")
    print("  1. 按 Ctrl+C 关闭程序")
    print("  2. 重新运行这个示例（main(5)）")
    print("  3. 程序会自动检测到中断状态，恢复执行")
    print("=" * 60)

    # 实际等待用户输入（演示时可以不输入直接关闭）
    user_input = input("\n或者现在就输入 y 确认执行: ").strip().lower()

    if user_input == "y":
        print("\n[继续执行]...")
        result2 = agent.invoke(None, config=config)
        print(f"[执行完成] {result2['messages'][-1].content}")
    else:
        print("\n[状态已保存] 下次运行程序时会检测到中断状态")

def example_5():
    """
    示例 5：检查点持久化 - 程序重启后恢复

    目标：演示 checkpoint 持久化的真实价值
    知识点：
      - 程序中断后状态保存在 PostgreSQL
      - 重启程序可以恢复到中断点
      - get_state() 检查当前状态
      - 从中断点继续执行
    """
    print("\n===== 示例 5：检查点持久化 - 程序重启后恢复 =====")

    from langchain.agents import create_agent
    from langchain.tools import tool

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：checkpoint 持久化的真实价值
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景：
    #   1. 第一次运行程序，执行到 interrupt_before=["tools"] 中断点
    #   2. 用户此时不输入，直接关闭程序（Ctrl+C 或关闭终端）
    #   3. 状态已保存在 PostgreSQL checkpoint 中
    #   4. 重启程序，从 checkpoint 恢复，继续等待用户审批
    #
    # 这展示了 checkpoint 的核心价值：
    #   - 状态不会因为程序重启而丢失
    #   - 长时间运行的流程可以在中断后恢复
    #   - 适合需要人工审批、跨天处理的工作流
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    @tool
    def transfer_money(recipient: str, amount: float) -> str:
        """
        转账给用户。

        参数:
            recipient: 收款人账户
            amount: 转账金额

        返回:
            转账结果
        """
        # 模拟转账
        print(f"\n  >>> [模拟转账] 收款人: {recipient}")
        print(f"  >>> [模拟转账] 金额: ¥{amount}")
        return f"已成功转账 ¥{amount} 给 {recipient}"

    @tool
    def get_account_balance(user_id: str) -> str:
        """
        查询账户余额。

        参数:
            user_id: 用户 ID

        返回:
            账户余额
        """
        balance_db = {
            "u001": 10000.00,
            "u002": 5000.00,
        }
        balance = balance_db.get(user_id, 0.0)
        return f"用户 {user_id} 的账户余额为 ¥{balance}"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 初始化 PostgresSaver 检查点保存器（使用连接池）
    checkpointer = get_checkpointer()

    # 创建带中断的 Agent（在工具执行前中断） 
    agent = create_agent(
        model=model,
        tools=[transfer_money, get_account_balance],
        system_prompt="你是一个银行客服助手，可以查询余额和转账。",
        checkpointer=checkpointer,
        interrupt_before=["tools"],  # 在工具执行前中断，等待人工审批
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 关键：使用固定的 thread_id，这样重启后可以恢复
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    THREAD_ID = "bank-transfer-session1"
    config = {"configurable": {"thread_id": THREAD_ID}, "callbacks": [langfuse_handler]}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 步骤 1：检查是否有已保存的状态（可能是上次中断的）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    state = agent.get_state(config)
    print(f"\n--- 步骤 1：检查是否有已保存的状态 ---\n{state}")
    if state.values and state.values.get("messages"):
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：state 结构
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # state.values → 当前保存的状态值（messages 等）
        # state.next → 下一步要执行的节点（如果是中断状态，会显示 ["tools"]）
        # state.created_at → 状态创建时间
        # state.config → 配置信息
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        print(f"[发现已保存的状态]")
        print(f"  - 消息数: {len(state.values.get('messages', []))}")
        print(f"  - 下一步: {state.next}")
        print(f"  - 状态时间: {state.created_at}")

        # 检查是否在中断状态（next 包含 "tools"）
        if state.next and "tools" in state.next:
            print("\n[检测到中断状态] 程序上次在工具执行前中断")

            # 获取最后一条消息，查看即将执行的工具
            last_msg = state.values["messages"][-1]
            print(f"\n[即将执行的操作]:")
            if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
                for tool_call in last_msg.tool_calls:
                    tool_name = tool_call.get("name", "未知")
                    tool_args = tool_call.get("args", {})
                    print(f"  - 工具: {tool_name}")
                    print(f"  - 参数: {tool_args}")

                    if tool_name == "transfer_money":
                        print(f"\n  💰 转账详情:")
                        print(f"     收款人: {tool_args.get('recipient', '未知')}")
                        print(f"     金额: ¥{tool_args.get('amount', 0)}")

            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            # 步骤 2：恢复执行（从 checkpoint 继续）
            # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            print("\n--- 步骤 2：恢复执行 ---")
            print("系统: 以上操作是上次中断的，请确认是否继续...")

            user_input = input("请输入 y 确认执行，输入 n 取消，输入 c 清除状态: ").strip().lower()

            if user_input == "y":
                print("\n[恢复执行] 继续执行上次中断的操作...")
                result = agent.invoke(None, config=config)  # None = 恢复中断状态

                final_msg = result["messages"][-1]
                print(f"\n[执行完成] {final_msg.content}")

            elif user_input == "n":
                print("\n[取消执行] 操作已取消，状态仍保留")

            elif user_input == "c":
                print("\n[清除状态] 正在清除保存的状态...")
                # 清除当前 thread_id 的状态
                agent.update_state(config, {"messages": []})
                print("状态已清除，下次运行将从头开始")

            else:
                print(f"\n[无效输入] '{user_input}'，状态保留")

        else:
            print("\n[状态已完成] 上次的对话已完成，开始新对话")
            # 开始新对话
            start_new_conversation(agent, config)

    else:
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 没有已保存的状态，开始新对话
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        print("[没有已保存的状态] 开始新对话")
        start_new_conversation(agent, config)

if __name__ == "__main__":
    example_5()
