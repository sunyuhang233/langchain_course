"""
Lesson 15 - 示例 4：异步子代理调用
源文件: lesson15_multi_agent_basics.py (example_4)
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

def example_4():
    """
    示例 4：异步子代理调用

    目标：掌握使用 asyncio 并行调用多个子代理
    知识点：
      - asyncio.gather 并行执行
      - 异步工具调用
      - 结果收集
    """
    print("\n===== 示例 4：异步子代理调用 =====")

    from langchain.agents import create_agent
    from langchain.tools import tool

    # ===== 定义多个子代理工具 =====

    @tool
    def get_market_analysis(region: str) -> str:
        """
        获取指定地区的市场分析。

        参数:
            region: 地区名称

        返回:
            市场分析报告
        """
        analysis_db = {
            "中国市场": "中国市场规模持续增长，预计 2024 年达到 5 万亿。消费升级为关键驱动力。",
            "美国市场": "美国市场成熟稳定，技术创新是主要竞争方向。AI 和云计算增长迅速。",
            "欧洲市场": "欧洲市场重视数据隐私和可持续发展，绿色科技需求旺盛。",
        }
        return analysis_db.get(region, f"暂无 {region} 的市场分析数据。")

    @tool
    def get_competitor_analysis(industry: str) -> str:
        """
        获取竞争对手分析。

        参数:
            industry: 行业名称

        返回:
            竞争对手分析报告
        """
        competitor_db = {
            "AI": "主要竞争者包括 OpenAI、Google、Anthropic。技术差异化是关键竞争策略。",
            "电商": "阿里巴巴、京东、拼多多三足鼎立。直播电商是新增长点。",
            "金融": "传统银行与金融科技公司竞争激烈。数字化服务是趋势。",
        }
        return competitor_db.get(industry, f"暂无 {industry} 行业的竞争分析。")

    @tool
    def get_risk_assessment(project_type: str) -> str:
        """
        进行项目风险评估。

        参数:
            project_type: 项目类型

        返回:
            风险评估报告
        """
        risk_db = {
            "技术项目": "风险等级：中等。主要风险：技术可行性、人才短缺、进度延迟。",
            "市场拓展": "风险等级：高。主要风险：市场竞争、用户需求不确定、资金投入大。",
            "产品升级": "风险等级：低。主要风险：用户体验变化、兼容性问题。",
        }
        return risk_db.get(project_type, f"暂无 {project_type} 项目的风险评估。")

    # ===== 创建领域专用 Agent =====
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    market_agent = create_agent(
        model=model,
        tools=[get_market_analysis],
        system_prompt="你是市场分析专家，提供各地区的市场分析报告。",
    )

    competitor_agent = create_agent(
        model=model,
        tools=[get_competitor_analysis],
        system_prompt="你是竞争对手分析专家，提供行业竞争格局分析。",
    )

    risk_agent = create_agent(
        model=model,
        tools=[get_risk_assessment],
        system_prompt="你是风险评估专家，为项目提供风险评估报告。",
    )

    # ===== 异步并行调用多个独立 Agent =====
    async def run_async_agents():
        """异步运行多个独立 Agent，模拟并行执行"""

        print("\n--- 异步 Agent 并行调用演示 ---")
        print("场景：为新项目同时执行市场分析、竞争分析和风险评估\n")

        # 定义三个 Agent 的调用任务
        tasks = [
            market_agent.ainvoke(
                {"messages": [("user", "分析一下中国市场的现状")]},
                config={"configurable": {"thread_id": "async-market-001"}, "callbacks": [langfuse_handler]},
            ),
            competitor_agent.ainvoke(
                {"messages": [("user", "AI 行业的竞争格局如何？")]},
                config={"configurable": {"thread_id": "async-competitor-001"}, "callbacks": [langfuse_handler]},
            ),
            risk_agent.ainvoke(
                {"messages": [("user", "评估一个技术项目的风险")]},
                config={"configurable": {"thread_id": "async-risk-001"}, "callbacks": [langfuse_handler]},
            ),
        ]

        # 使用 asyncio.gather 并行执行所有任务
        print("[并行执行中...]")
        results = await asyncio.gather(*tasks)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：ainvoke() + asyncio.gather()
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # ainvoke() 是 invoke() 的异步版本。
        #
        # invoke() 是同步方法，会阻塞等待模型返回结果。
        # ainvoke() 是异步方法，用于 async/await 场景。
        #
        #   # 同步
        #   result = agent.invoke({"messages": [("user", "你好")]})
        #
        #   # 异步
        #   result = await agent.ainvoke({"messages": [("user", "你好")]})
        #
        # 在多 Agent 场景中，异步调用可以实现并行执行：
        #
        # 串行执行（总耗时 = 各 Agent 耗时之和）:
        #   result_a = agent_a.invoke(input)
        #   result_b = agent_b.invoke(input)
        #
        # 并行执行（总耗时 = 最慢的 Agent 耗时）:
        #   results = await asyncio.gather(
        #       agent_a.ainvoke(input),
        #       agent_b.ainvoke(input),
        #   )
        #
        # asyncio.gather() 接收多个 coroutine，并发执行并返回结果列表。
        # 所有任务同时启动，等待最慢的那个完成后统一返回。
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        # 收集并展示结果
        print("\n[结果聚合]")
        print("=" * 60)

        print("\n[1/3] 市场分析报告:")
        print(results[0]["messages"][-1].content)

        print("\n[2/3] 竞争对手分析报告:")
        print(results[1]["messages"][-1].content)

        print("\n[3/3] 风险评估报告:")
        print(results[2]["messages"][-1].content)

        print("\n" + "=" * 60)
        print("--- 异步 Agent 执行完成 ---")

    # 运行异步任务
    asyncio.run(run_async_agents())

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 同步 vs 异步 Agent 对比
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n" + "=" * 60)
    print("同步 vs 异步 Agent 对比")
    print("=" * 60)
    print(
        """
    ┌─────────────┬─────────────────────┬─────────────────────────┐
    │    特性     │     同步 (Sync)     │    异步 (Async)         │
    ├─────────────┼─────────────────────┼─────────────────────────┤
    │ 调用方式    │ 顺序执行，阻塞等待   │ 并行执行，不阻塞         │
    │ 适用场景    │ 需要前一个结果继续   │ 独立任务，无需等待       │
    │ 实现复杂度  │ 简单                │ 较复杂（需要 async/await） │
    │ 总耗时      │ T1 + T2 + T3        │ max(T1, T2, T3)         │
    └─────────────┴─────────────────────┴─────────────────────────┘

    选择建议：
    - 同步：任务之间有依赖关系，需要按顺序执行
    - 异步：任务相互独立，可以并行执行以提高效率
    """
    )

if __name__ == "__main__":
    example_4()
