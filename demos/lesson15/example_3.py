"""
Lesson 15 - 示例 3：真正的子代理模式 - 主代理调用子代理
源文件: lesson15_multi_agent_basics.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
import asyncio
import json
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：真正的子代理模式 - 主代理调用子代理

    目标：掌握真正的子代理模式实现
    知识点：
      - 子代理的创建与封装
      - 用@tool 包装子代理的 invoke 方法
      - 主代理调用子代理（而非普通工具函数）
      - PostgresSaver 持久化存储
    """
    print("\n===== 示例 3：真正的子代理模式 =====")

    from langchain.agents import create_agent
    from langchain.tools import tool
    from psycopg_pool import ConnectionPool
    from langgraph.checkpoint.postgres import PostgresSaver
    from psycopg.rows import dict_row

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 数据库连接配置
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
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
        """
        connection_kwargs = {
            "autocommit": True,
            "prepare_threshold": 0,
            "row_factory": dict_row,
        }
        pool = ConnectionPool(
            conninfo=db_uri,
            max_size=max_size,
            kwargs=connection_kwargs,
        )

        checkpointer = PostgresSaver(pool)
        if setup:
            checkpointer.setup()

        return checkpointer

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 步骤 1：创建子代理（独立的专用 agent）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n[步骤 1] 创建子代理...")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 数据分析子代理
    data_analyst_agent = create_agent(
        model=model,
        tools=[],  # 子代理可以有自己专用的工具
        system_prompt="""你是数据分析专家，专门分析销售、用户等数据。
请直接返回格式化的数据分析结果，使用 JSON 格式。

可用数据：
- 销售数据：total_revenue=5000000, total_orders=12500, avg_order_value=400
- 用户数据：total_users=250000, monthly_active=180000, retention_rate=72%""",
    )

    # 内容撰写子代理
    content_writer_agent = create_agent(
        model=model,
        tools=[],
        system_prompt="""你是内容创作专家，专门撰写新闻稿、博客等内容。
请直接返回撰写的完整内容，语气专业。

可写主题：
- 产品发布：性能提升 40%，新增 AI 功能，用户体验优化
- 技术博客：LangChain Agent 构建，自动化代码生成""",
    )

    # 项目管理子代理
    project_manager_agent = create_agent(
        model=model,
        tools=[],
        system_prompt="""你是项目管理专家，提供排期、分工等建议。
请直接返回结构化的项目管理建议。

常用模板：
- 排期：需求分析 (1 周) → 设计开发 (3 周) → 测试优化 (1 周) → 上线监控
- 分工：产品、开发、测试、运维各司其职""",
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 步骤 2：将子代理封装为工具（真正的子代理模式！）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("[步骤 2] 将子代理封装为工具...")

    @tool
    def delegate_to_data_analyst(query: str) -> str:
        """
        将数据分析任务委托给数据分析子代理。

        参数:
            query: 数据分析需求，如"分析今年的销售数据"

        返回:
            数据分析子代理的分析结果
        """
        # 真正的子代理模式：调用子 agent 的 invoke 方法
        result = data_analyst_agent.invoke(
            {"messages": [("user", f"请分析：{query}")]}, config={"callbacks": [langfuse_handler]}
        )
        return result["messages"][-1].content

    @tool
    def delegate_to_content_writer(topic: str) -> str:
        """
        将内容撰写任务委托给内容创作子代理。

        参数:
            topic: 内容主题，如"写一篇产品发布新闻稿"

        返回:
            内容撰写子代理的创作结果
        """
        result = content_writer_agent.invoke(
            {"messages": [("user", f"请撰写：{topic}")]}, config={"callbacks": [langfuse_handler]}
        )
        return result["messages"][-1].content

    @tool
    def delegate_to_project_manager(task: str) -> str:
        """
        将项目管理任务委托给项目管理子代理。

        参数:
            task: 项目管理需求，如"新项目怎么做排期和分工"

        返回:
            项目管理子代理的建议
        """
        result = project_manager_agent.invoke(
            {"messages": [("user", f"请指导：{task}")]}, config={"callbacks": [langfuse_handler]}
        )
        return result["messages"][-1].content

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 步骤 3：创建主代理（协调者），工具是子代理
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("[步骤 3] 创建主代理（协调者）...")

    # 使用 PostgresSaver 持久化存储对话状态
    checkpointer = get_checkpointer()

    # 主代理：负责任务分解和委托
    # 关键点：tools 参数传入的是子代理封装的工具，不是普通函数！
    coordinator_agent = create_agent(
        model=model,
        tools=[delegate_to_data_analyst, delegate_to_content_writer, delegate_to_project_manager],
        checkpointer=checkpointer,
        system_prompt="""你是一个任务协调者，负责将用户的需求分解并委托给合适的子代理：

- 数据分析需求（如"分析销售数据"、"用户增长情况"）→ 调用 delegate_to_data_analyst
- 内容撰写需求（如"写新闻稿"、"写博客文章"）→ 调用 delegate_to_content_writer
- 项目管理需求（如"排期"、"分工"、"团队管理"）→ 调用 delegate_to_project_manager

请准确判断用户的需求类型，自动调用对应的子代理处理。""",
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 步骤 4：演示子代理模式
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n[步骤 4] 演示主代理调用子代理...")
    print("\n--- 任务分解与委托演示（真正的子代理模式） ---")

    config = {"configurable": {"thread_id": "subagent-001"}, "callbacks": [langfuse_handler]}

    # 场景 1：主代理自动调用数据分析子代理
    print("\n[场景 1] 数据分析委托")
    user_input1 = "帮我分析一下今年的销售数据"
    print(f"用户：{user_input1}")
    print("  → 主代理判断需要数据分析，自动调用数据分析子代理")
    result1 = coordinator_agent.invoke(
        {"messages": [("user", user_input1)]},
        config=config,
    )
    print(f"协调者：{result1['messages'][-1].content[:200]}...")

    # 场景 2：主代理自动调用内容撰写子代理
    print("\n[场景 2] 内容撰写委托")
    user_input2 = "帮我写一篇产品发布的新闻稿"
    print(f"用户：{user_input2}")
    print("  → 主代理判断需要内容撰写，自动调用内容撰写子代理")
    result2 = coordinator_agent.invoke(
        {"messages": [("user", user_input2)]},
        config=config,
    )
    print(f"协调者：{result2['messages'][-1].content[:200]}...")

    # 场景 3：主代理自动调用项目管理子代理
    print("\n[场景 3] 项目管理委托")
    user_input3 = "新项目怎么做排期和分工？"
    print(f"用户：{user_input3}")
    print("  → 主代理判断需要项目管理，自动调用项目管理子代理")
    result3 = coordinator_agent.invoke(
        {"messages": [("user", user_input3)]},
        config=config,
    )
    print(f"协调者：{result3['messages'][-1].content[:200]}...")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 总结
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 总结：真正的子代理模式 ---")
    print("1. 子代理是独立的 Agent（用 create_agent 创建）")
    print("2. 用@tool 包装子代理的 invoke 方法，使其可作为工具被调用")
    print("3. 主代理的 tools 参数传入子代理封装的工具")
    print("4. 主代理根据用户输入自动决定调用哪个子代理")
    print("\n与工具函数模式的区别：")
    print("- 工具函数：@tool 返回硬编码/模拟的数据")
    print("- 子代理模式：@tool 调用另一个 Agent，该 Agent 有完整的推理和工具使用能力")

if __name__ == "__main__":
    example_3()
