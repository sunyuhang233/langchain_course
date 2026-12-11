"""
Lesson 19 - 示例 5：综合实战 - 数据分析流水线
源文件: lesson19_multi_agent_workflow.py (example_5)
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

def example_5():
    """
    示例 5：综合实战 - 数据分析流水线

    目标：构建完整的数据分析流水线工作流
    知识点：
      - 多阶段数据处理管道
      - 数据传递与上下文管理
      - 质量控制与异常处理
      - 完整的生产级实现
    """
    print("\n===== 示例 5：综合实战 - 数据分析流水线 =====")

    # 模拟电商销售数据
    raw_sales_data = [
        {"date": "2026-04-01", "product": "iPhone", "region": "华东", "quantity": 120, "revenue": 718800},
        {"date": "2026-04-01", "product": "MacBook", "region": "华北", "quantity": 45, "revenue": 584550},
        {"date": "2026-04-01", "product": "iPad", "region": "华南", "quantity": 80, "revenue": 383200},
        {"date": "2026-04-02", "product": "iPhone", "region": "华北", "quantity": 95, "revenue": 569050},
        {"date": "2026-04-02", "product": "MacBook", "region": "华东", "quantity": 38, "revenue": 493620},
        {"date": "2026-04-02", "product": "iPad", "region": "华南", "quantity": 72, "revenue": 344880},
        {"date": "2026-04-03", "product": "iPhone", "region": "华南", "quantity": 110, "revenue": 658900},
        {"date": "2026-04-03", "product": "MacBook", "region": "华东", "quantity": 52, "revenue": 675480},
        {"date": "2026-04-03", "product": "iPad", "region": "华北", "quantity": 65, "revenue": 311350},
    ]

    # 流水线状态
    pipeline_state = {
        "raw_data_count": len(raw_sales_data),
        "cleaned_data": [],
        "aggregations": {},
        "insights": [],
        "report": "",
    }

    # ---- 工具定义 ----
    @tool
    def clean_and_validate(data_summary: str) -> str:
        """
        数据清洗与验证。
        检查缺失值、异常值，验证数据完整性。
        """
        print(f"  [流水线阶段 1] 数据清洗与验证...")
        pipeline_state["cleaned_data"] = raw_sales_data  # 模拟清洗后数据

        issues = []
        total_revenue = sum(d["revenue"] for d in raw_sales_data)
        avg_revenue = total_revenue / len(raw_sales_data)

        # 检测异常值（超过平均值 1.5 倍）
        for d in raw_sales_data:
            if d["revenue"] > avg_revenue * 1.5:
                issues.append(f"  - 异常值: {d['date']} {d['product']} 收入 {d['revenue']} (平均 {avg_revenue:.0f})")

        result = (
            f"数据清洗完成:\n"
            f"  原始记录: {len(raw_sales_data)} 条\n"
            f"  有效记录: {len(raw_sales_data)} 条\n"
            f"  总收入: {total_revenue:,} 元\n"
            f"  平均收入: {avg_revenue:,.0f} 元/条\n"
        )
        if issues:
            result += f"  发现 {len(issues)} 个异常值:\n" + "\n".join(issues)
        print(result)
        return result

    @tool
    def aggregate_by_product(data_summary: str) -> str:
        """按产品聚合销售数据。"""
        print(f"  [流水线阶段 2] 按产品聚合...")
        agg = {}
        for d in raw_sales_data:
            p = d["product"]
            if p not in agg:
                agg[p] = {"quantity": 0, "revenue": 0, "count": 0}
            agg[p]["quantity"] += d["quantity"]
            agg[p]["revenue"] += d["revenue"]
            agg[p]["count"] += 1

        pipeline_state["aggregations"]["by_product"] = agg

        result = "产品维度聚合:\n"
        for product, stats in agg.items():
            avg = stats["revenue"] / stats["count"]
            result += f"  {product}: 销量 {stats['quantity']}, 总收入 {stats['revenue']:,}, 日均 {avg:,.0f}\n"
        print(result)
        return result

    @tool
    def aggregate_by_region(data_summary: str) -> str:
        """按地区聚合销售数据。"""
        print(f"  [流水线阶段 3] 按地区聚合...")
        agg = {}
        for d in raw_sales_data:
            r = d["region"]
            if r not in agg:
                agg[r] = {"quantity": 0, "revenue": 0, "count": 0}
            agg[r]["quantity"] += d["quantity"]
            agg[r]["revenue"] += d["revenue"]
            agg[r]["count"] += 1

        pipeline_state["aggregations"]["by_region"] = agg

        result = "地区维度聚合:\n"
        for region, stats in agg.items():
            result += f"  {region}: 销量 {stats['quantity']}, 总收入 {stats['revenue']:,}\n"
        print(result)
        return result

    @tool
    def generate_insights(aggregations: str) -> str:
        """基于聚合结果生成业务洞察。"""
        print(f"  [流水线阶段 4] 生成业务洞察...")
        by_product = pipeline_state["aggregations"].get("by_product", {})
        by_region = pipeline_state["aggregations"].get("by_region", {})

        insights = []

        # 产品洞察
        if by_product:
            top_product = max(by_product.items(), key=lambda x: x[1]["revenue"])
            insights.append(f"最畅销产品: {top_product[0]} (总收入 {top_product[1]['revenue']:,} 元)")

        # 地区洞察
        if by_region:
            top_region = max(by_region.items(), key=lambda x: x[1]["revenue"])
            insights.append(f"最佳销售地区: {top_region[0]} (总收入 {top_region[1]['revenue']:,} 元)")

        total_revenue = sum(d["revenue"] for d in raw_sales_data)
        insights.append(f"3 天总营收: {total_revenue:,} 元")

        pipeline_state["insights"] = insights
        result="业务洞察:\n" + "\n".join(f"  - {i}" for i in insights)
        print(result)
        return result

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_agent(
        model=model,
        tools=[clean_and_validate, aggregate_by_product, aggregate_by_region, generate_insights],
        system_prompt="""你是一个数据分析流水线协调助手。
按顺序调用各个分析工具，最终生成一份完整的数据分析报告。
每个阶段的结果会传递到下一阶段。""",
    )

    # ---- 执行数据分析流水线 ----
    print(f"\n{'='*60}")
    print("数据分析流水线启动")
    print(f"{'='*60}")
    print(f"原始数据: {pipeline_state['raw_data_count']} 条记录")

    # 阶段 1-4：流水线执行
    steps = [
        ("数据清洗", "请对销售数据进行清洗和验证，数据量: 9 条"),
        ("产品聚合", "请按产品维度聚合销售数据"),
        ("地区聚合", "请按地区维度聚合销售数据"),
        ("生成洞察", "请基于聚合结果生成业务洞察"),
    ]

    for step_name, prompt in steps:
        print(f"\n--- 流水线阶段: {step_name} ---")
        try:
            result = agent.invoke({"messages": [("user", prompt)]}, config={"callbacks": [langfuse_handler]})
            print(f"  完成: {result['messages'][-1].content[:100]}...")
        except Exception as e:
            print(f"  错误: {step_name} 失败 - {e}")
            print("  流水线终止")
            break
    else:
        # 所有阶段成功完成
        print(f"\n{'='*60}")
        print("数据分析流水线执行完成！")
        print(f"{'='*60}")

        # 最终报告生成
        final_agent = create_agent(
            model=model,
            tools=[],
            system_prompt="""你是一个数据分析报告撰写助手。
根据以下流水线结果生成一份简洁的管理报告。""",
        )

        report_prompt = (
            f"请基于以下数据分析结果生成管理报告:\n"
            f"- 数据记录: {pipeline_state['raw_data_count']} 条\n"
            f"- 洞察: {', '.join(pipeline_state['insights'])}"
        )
        final_result = final_agent.invoke(
            {"messages": [("user", report_prompt)]}, config={"callbacks": [langfuse_handler]}
        )
        print(f"\n最终管理报告:\n{final_result['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
