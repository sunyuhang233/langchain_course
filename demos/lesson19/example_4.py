"""
Lesson 19 - 示例 4：并行任务处理
源文件: lesson19_multi_agent_workflow.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_4():
    """
    示例 4：并行任务处理

    目标：实现多个独立任务的并行执行与结果汇总
    知识点：
      - 任务分解与并行调度
      - 结果聚合模式
      - 并发控制
    """
    print("\n===== 示例 4：并行任务处理 =====")

    # 模拟月度报告任务
    report_tasks = {
        "sales": {"name": "销售报告", "data": {"total_revenue": 580000, "orders": 1200, "avg_order": 483}},
        "marketing": {"name": "市场报告", "data": {"campaigns": 15, "leads": 3500, "conversion_rate": 0.042}},
        "support": {"name": "客服报告", "data": {"tickets": 890, "resolved": 845, "satisfaction": 4.6}},
        "engineering": {"name": "工程报告", "data": {"deploys": 42, "bugs_fixed": 67, "uptime": 99.95}},
    }

    # ---- 并行工具 ----
    @tool
    def generate_sales_report(data: dict) -> str:
        """生成销售报告摘要。"""
        revenue = data.get("total_revenue", 0)
        orders = data.get("orders", 0)
        return (
            f"【销售报告】\n"
            f"  总收入: {revenue:,} 元\n"
            f"  订单数: {orders:,}\n"
            f"  平均订单金额: {data.get('avg_order', 0):.0f} 元\n"
            f"  评级: {'优秀' if revenue > 500000 else '良好'}"
        )

    @tool
    def generate_marketing_report(data: dict) -> str:
        """生成市场报告摘要。"""
        return (
            f"【市场报告】\n"
            f"  活动数: {data.get('campaigns', 0)}\n"
            f"  潜在客户: {data.get('leads', 0):,}\n"
            f"  转化率: {data.get('conversion_rate', 0)*100:.1f}%\n"
            f"  评级: {'优秀' if data.get('conversion_rate', 0) > 0.05 else '良好'}"
        )

    @tool
    def generate_support_report(data: dict) -> str:
        """生成客服报告摘要。"""
        resolved = data.get("resolved", 0)
        total = data.get("tickets", 0)
        rate = resolved / total if total > 0 else 0
        return (
            f"【客服报告】\n"
            f"  工单总数: {total:,}\n"
            f"  已解决: {resolved:,} (解决率 {rate*100:.1f}%)\n"
            f"  满意度: {data.get('satisfaction', 0):.1f}/5.0\n"
            f"  评级: {'优秀' if data.get('satisfaction', 0) >= 4.5 else '良好'}"
        )

    @tool
    def generate_engineering_report(data: dict) -> str:
        """生成工程报告摘要。"""
        return (
            f"【工程报告】\n"
            f"  部署次数: {data.get('deploys', 0)}\n"
            f"  修复 Bug: {data.get('bugs_fixed', 0)}\n"
            f"  可用率: {data.get('uptime', 0):.2f}%\n"
            f"  评级: {'优秀' if data.get('uptime', 0) >= 99.9 else '良好'}"
        )

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[generate_sales_report, generate_marketing_report, generate_support_report, generate_engineering_report],
        system_prompt="""你是一个报告生成助手。
根据提供的数据类型和数据，调用相应的报告生成工具。
每个报告独立生成，互不影响。""",
    )

    # ---- 并行任务执行（模拟并行） ----
    print("\n--- 开始并行报告生成 ---")
    results = {}

    # 在实际场景中，这些调用可以真正并行执行（如使用 asyncio.gather）
    # 这里按顺序模拟并行效果
    for task_key, task_info in report_tasks.items():
        print(f"\n[并行任务] 正在生成 {task_info['name']}...")
        result = agent.invoke(
            {"messages": [("user", f"请生成{task_info['name']}，数据: {task_info['data']}")]},
            config={"callbacks": [langfuse_handler]},
        )
        results[task_key] = result["messages"][-1].content
        print(f"  {task_info['name']} 生成完成")

    # ---- 结果汇总 ----
    print(f"\n{'='*60}")
    print("月度报告汇总")
    print(f"{'='*60}")
    for key, content in results.items():
        print(f"\n{content}")

if __name__ == "__main__":
    example_4()
