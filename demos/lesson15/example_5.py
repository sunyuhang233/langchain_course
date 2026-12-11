"""
Lesson 15 - 示例 5：真正的子代理模式 - 主代理协调多领域评审
源文件: lesson15_multi_agent_basics.py (example_5)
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

def example_5():
    """
    示例 5：真正的子代理模式 - 主代理协调多领域评审

    目标：掌握真正的子代理模式，主代理作为协调者调用子代理
    知识点：
      - 子代理的创建与封装
      - 用@tool 包装子代理的 invoke 方法
      - 主代理调用子代理（而非外部代码直接调用）
      - 异步子代理调用与结果聚合
    """
    print("\n===== 示例 5：真正的子代理模式 - 主代理协调多领域评审 =====")

    from langchain.agents import create_agent
    from langchain.tools import tool
    from datetime import datetime

    # ===== 步骤 1：定义子代理专用的工具 =====

    @tool
    def get_technical_review(feature: str) -> str:
        """
        获取技术评审报告。

        参数:
            feature: 功能或技术特性

        返回:
            技术评审意见
        """
        reviews = {
            "AI 功能": json.dumps(
                {
                    "可行性": "高",
                    "技术栈": "Python + LangChain + LLM API",
                    "预计工时": "4-6 周",
                    "风险点": "模型 API 稳定性、响应延迟",
                    "建议": "先做 POC 验证，再全面开发",
                },
                ensure_ascii=False,
                indent=2,
            ),
            "数据看板": json.dumps(
                {
                    "可行性": "高",
                    "技术栈": "React + ECharts + 数据 API",
                    "预计工时": "2-3 周",
                    "风险点": "数据实时性、大数据量性能",
                    "建议": "采用异步加载，做好分页和缓存",
                },
                ensure_ascii=False,
                indent=2,
            ),
        }
        return reviews.get(feature, f"暂无 '{feature}' 的技术评审数据。")

    @tool
    def get_product_review(feature: str) -> str:
        """
        获取产品评审报告。

        参数:
            feature: 产品功能

        返回:
            产品评审意见
        """
        reviews = {
            "AI 功能": json.dumps(
                {
                    "用户价值": "高 - 提升效率和体验",
                    "市场需求": "强烈 - 竞品已在布局",
                    "优先级": "P0（最高）",
                    "用户体验": "需简化操作流程，提供清晰引导",
                    "建议": "聚焦核心场景，避免功能膨胀",
                },
                ensure_ascii=False,
                indent=2,
            ),
            "数据看板": json.dumps(
                {
                    "用户价值": "中 - 辅助决策",
                    "市场需求": "中等 - 内部需求为主",
                    "优先级": "P1",
                    "用户体验": "需直观清晰，避免信息过载",
                    "建议": "先做核心指标，后续迭代丰富",
                },
                ensure_ascii=False,
                indent=2,
            ),
        }
        return reviews.get(feature, f"暂无 '{feature}' 的产品评审数据。")

    @tool
    def get_business_review(feature: str) -> str:
        """
        获取商业评审报告。

        参数:
            feature: 商业功能

        返回:
            商业评审意见
        """
        reviews = {
            "AI 功能": json.dumps(
                {
                    "商业价值": "高 - 差异化竞争优势",
                    "收入影响": "预计提升 15-20% 客单价",
                    "成本估算": "初期投入 50-80 万",
                    "ROI": "预计 6 个月内回本",
                    "建议": "可作为核心卖点推广",
                },
                ensure_ascii=False,
                indent=2,
            ),
            "数据看板": json.dumps(
                {
                    "商业价值": "中 - 提升客户留存",
                    "收入影响": "间接影响，预计降低 5% 流失率",
                    "成本估算": "初期投入 20-30 万",
                    "ROI": "预计 12 个月回本",
                    "建议": "作为增值服务提供",
                },
                ensure_ascii=False,
                indent=2,
            ),
        }
        return reviews.get(feature, f"暂无 '{feature}' 的商业评审数据。")

    # ===== 步骤 2：创建子代理（独立的领域专用 Agent）=====
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.2)

    # 技术评审子代理
    technical_agent = create_agent(
        model=model,
        tools=[get_technical_review],
        system_prompt="你是技术评审专家，从技术可行性、架构、风险等角度评估功能。",
    )

    product_agent = create_agent(
        model=model,
        tools=[get_product_review],
        system_prompt="你是产品评审专家，从用户价值、市场需求、体验等角度评估功能。",
    )

    business_agent = create_agent(
        model=model,
        tools=[get_business_review],
        system_prompt="你是商业评审专家，从商业价值、ROI、成本等角度评估功能。",
    )

    # ===== 步骤 3：将子代理封装为工具（真正的子代理模式！）=====
    # 关键：用@tool 包装子代理的 invoke 方法，使其可作为工具被主代理调用

    @tool
    def call_technical_agent(query: str) -> str:
        """
        调用技术评审子代理。

        参数:
            query: 技术评审需求

        返回:
            技术评审子代理的评审结果
        """
        result = technical_agent.invoke({"messages": [("user", query)]}, config={"callbacks": [langfuse_handler]})
        return result["messages"][-1].content

    @tool
    def call_product_agent(query: str) -> str:
        """
        调用产品评审子代理。

        参数:
            query: 产品评审需求

        返回:
            产品评审子代理的评审结果
        """
        result = product_agent.invoke({"messages": [("user", query)]}, config={"callbacks": [langfuse_handler]})
        return result["messages"][-1].content

    @tool
    def call_business_agent(query: str) -> str:
        """
        调用商业评审子代理。

        参数:
            query: 商业评审需求

        返回:
            商业评审子代理的评审结果
        """
        result = business_agent.invoke({"messages": [("user", query)]}, config={"callbacks": [langfuse_handler]})
        return result["messages"][-1].content

    # ===== 步骤 4：创建主代理（协调者），工具是子代理 =====
    # 关键：主代理的 tools 参数传入的是子代理封装的工具，不是普通函数！

    coordinator_agent = create_agent(
        model=model,
        tools=[call_technical_agent, call_product_agent, call_business_agent],
        system_prompt="""你是一个任务协调者，负责将用户的需求分解并委托给合适的子代理：

- 技术评审需求（如"技术可行性"、"架构评估"、"技术风险"）→ 调用 call_technical_agent
- 产品评审需求（如"产品价值"、"市场需求"、"用户体验"）→ 调用 call_product_agent
- 商业评审需求（如"商业价值"、"ROI"、"成本估算"）→ 调用 call_business_agent

请准确判断用户的需求类型，自动调用对应的子代理处理。""",
    )

    # ===== 步骤 5：演示主代理调用子代理（真正的子代理模式）=====
    print("\n--- 真正的子代理模式演示 ---")
    print("场景：用户向主代理提出综合评审需求，主代理自动分解并调用子代理\n")

    config = {"configurable": {"thread_id": "coordinator-001"}, "callbacks": [langfuse_handler]}

    # 场景 1：主代理自动调用技术评审子代理
    print("[场景 1] 技术评审委托")
    user_input1 = "帮我做一下 AI 功能的技术评审"
    print(f"用户：{user_input1}")
    print("  → 主代理判断需要技术评审，自动调用技术评审子代理")
    result1 = coordinator_agent.invoke(
        {"messages": [("user", user_input1)]},
        config=config,
    )
    print(f"协调者：{result1['messages'][-1].content[:300]}...\n")

    # 场景 2：主代理自动调用产品评审子代理
    print("[场景 2] 产品评审委托")
    user_input2 = "帮我做一下 AI 功能的产品评审"
    print(f"用户：{user_input2}")
    print("  → 主代理判断需要产品评审，自动调用产品评审子代理")
    result2 = coordinator_agent.invoke(
        {"messages": [("user", user_input2)]},
        config=config,
    )
    print(f"协调者：{result2['messages'][-1].content[:300]}...\n")

    # 场景 3：主代理自动调用商业评审子代理
    print("[场景 3] 商业评审委托")
    user_input3 = "帮我做一下 AI 功能的商业评审"
    print(f"用户：{user_input3}")
    print("  → 主代理判断需要商业评审，自动调用商业评审子代理")
    result3 = coordinator_agent.invoke(
        {"messages": [("user", user_input3)]},
        config=config,
    )
    print(f"协调者：{result3['messages'][-1].content[:300]}...\n")

    # ===== 步骤 6：异步并行调用多个子代理（高级用法）=====
    # 说明：这是子代理模式的另一种用法，外部代码直接调用子代理（非主代理协调）
    async def run_parallel_with_aggregation():
        """并行执行多个子代理并聚合结果"""

        print("\n--- 异步并行调用子代理演示 ---")
        feature_name = "数据看板"
        print(f"场景：对 '{feature_name}' 同时执行技术、产品、商业评审（外部代码控制）\n")

        # 并行执行三个评审
        tasks = [
            technical_agent.ainvoke(
                {"messages": [("user", f"帮我做一下 {feature_name} 的技术评审")]},
                config={"configurable": {"thread_id": "parallel-tech-001"}, "callbacks": [langfuse_handler]},
            ),
            product_agent.ainvoke(
                {"messages": [("user", f"帮我做一下 {feature_name} 的产品评审")]},
                config={"configurable": {"thread_id": "parallel-product-001"}, "callbacks": [langfuse_handler]},
            ),
            business_agent.ainvoke(
                {"messages": [("user", f"帮我做一下 {feature_name} 的商业评审")]},
                config={"configurable": {"thread_id": "parallel-business-001"}, "callbacks": [langfuse_handler]},
            ),
        ]

        print("[并行执行中，请稍候...]")
        results = await asyncio.gather(*tasks)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 代码解释：asyncio.gather() 并行执行
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # asyncio.gather() 接收多个 coroutine，并发执行并返回结果列表。
        #
        # 串行执行（总耗时 = 各 Agent 耗时之和）:
        #   result_a = agent_a.invoke(input)
        #   result_b = agent_b.invoke(input)
        #   result_c = agent_c.invoke(input)
        #
        # 并行执行（总耗时 = 最慢的 Agent 耗时）:
        #   results = await asyncio.gather(
        #       agent_a.ainvoke(input),
        #       agent_b.ainvoke(input),
        #       agent_c.ainvoke(input),
        #   )
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        # 聚合结果生成统一报告
        print("\n" + "=" * 60)
        print(f"       综合评审报告 - {feature_name}")
        print(f"       生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("=" * 60)

        # 技术评审结果
        print("\n【技术评审】")
        print(results[0]["messages"][-1].content)

        # 产品评审结果
        print("\n【产品评审】")
        print(results[1]["messages"][-1].content)

        # 商业评审结果
        print("\n【商业评审】")
        print(results[2]["messages"][-1].content)

        # 综合结论
        print("\n" + "=" * 60)
        print("【综合结论】")
        print("- 技术可行性：高")
        print("- 产品价值：中")
        print("- 商业价值：中")
        print("- 建议：作为增值服务提供")
        print("=" * 60)

    # 运行异步并行聚合任务
    asyncio.run(run_parallel_with_aggregation())

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 总结
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 总结：真正的子代理模式 ---")
    print("1. 子代理是独立的 Agent（用 create_agent 创建）")
    print("2. 用@tool 包装子代理的 invoke 方法，使其可作为工具被调用")
    print("3. 主代理的 tools 参数传入子代理封装的工具")
    print("4. 主代理根据用户输入自动决定调用哪个子代理")
    print("\n与示例 4 的区别：")
    print("- 示例 4：独立 Agent 模式，外部代码控制执行顺序")
    print("- 示例 5：子代理模式，主代理（协调者）自动调用子代理")

if __name__ == "__main__":
    example_5()
