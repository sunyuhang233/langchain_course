"""
Lesson 18 - 示例 1：基础技能定义
源文件: lesson18_multi_agent_tools.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_1():
    """
    示例 1：基础技能定义

    目标：理解技能的基本概念和定义方式
    知识点：
      - 技能与工具的关系
      - 技能的元数据（名称、描述、触发条件）
      - 技能的注册与调用
    """
    print("\n===== 示例 1：基础技能定义 =====")

    # 技能 1：数据分析技能
    @tool
    def analyze_trend(data_type: str, period: str) -> str:
        """
        数据分析技能 - 分析趋势。

        参数:
            data_type: 数据类型（如 "销售额"、"用户增长"）
            period: 时间周期（如 "本月"、"本季度"）

        返回:
            趋势分析结果
        """
        trends = {
            "销售额_本月": "本月销售额 120 万，环比增长 15%",
            "销售额_本季度": "本季度销售额 350 万，同比增长 22%",
            "用户增长_本月": "本月新增用户 5000 人，环比增长 8%",
            "用户增长_本季度": "本季度新增用户 15000 人，同比增长 30%",
        }
        key = f"{data_type}_{period}"
        return trends.get(key, "暂无相关数据")

    # 技能 2：报告生成技能
    @tool
    def generate_report(report_type: str, include_charts: bool = False) -> str:
        """
        报告生成技能 - 生成分析报告。

        参数:
            report_type: 报告类型（如 "周报"、"月报"、"季报"）
            include_charts: 是否包含图表

        返回:
            报告摘要
        """
        reports = {
            "周报": "本周核心指标：DAU 10 万，转化率 3.2%，营收 28 万",
            "月报": "本月核心指标：MAU 45 万，留存率 65%，营收 120 万",
            "季报": "本季核心指标：总收入 350 万，毛利率 42%，净利率 18%",
        }
        base = reports.get(report_type, "暂无相关报告")
        if include_charts:
            base += "\n[图表] 趋势图已生成，请查收附件"
        return base

    # 技能 3：预测技能
    @tool
    def predict_metric(metric: str, horizon: str) -> str:
        """
        预测技能 - 基于历史数据预测未来指标。

        参数:
            metric: 预测指标（如 "营收"、"用户数"）
            horizon: 预测周期（如 "下月"、"下季度"）

        返回:
            预测结果
        """
        predictions = {
            "营收_下月": "预测下月营收 135 万（置信区间：120-150 万）",
            "营收_下季度": "预测下季度营收 400 万（同比增长 14%）",
            "用户数_下月": "预测下月新增用户 5500 人",
        }
        key = f"{metric}_{horizon}"
        return predictions.get(key, "数据不足，无法预测")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建具备多项技能的代理
    analyst_agent = create_agent(
        model=model,
        tools=[analyze_trend, generate_report, predict_metric],
        system_prompt="""你是一个数据分析助手，拥有以下技能：
- analyze_trend：分析数据趋势
- generate_report：生成分析报告
- predict_metric：预测未来指标

请根据用户需求，选择合适的技能完成任务。""",
    )

    # 测试场景 1：趋势分析
    print("\n--- 场景 1：使用数据分析技能 ---")
    print("用户: 本月的销售额情况如何？")
    result1 = analyst_agent.invoke(
        {"messages": [("user", "分析本月销售额的趋势")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result1['messages'][-1].content}")

    # 测试场景 2：报告生成
    print("\n--- 场景 2：使用报告生成技能 ---")
    print("用户: 帮我生成一份月报")
    result2 = analyst_agent.invoke(
        {"messages": [("user", "请生成一份月报，包含图表")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result2['messages'][-1].content}")

    # 测试场景 3：预测
    print("\n--- 场景 3：使用预测技能 ---")
    print("用户: 预测一下下个月的营收")
    result3 = analyst_agent.invoke(
        {"messages": [("user", "预测下个月的营收指标")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result3['messages'][-1].content}")

    print("\n--- 技能定义总结 ---")
    print("1. 每个技能是一个独立的工具函数")
    print("2. 技能包含清晰的文档字符串（描述、参数、返回值）")
    print("3. 代理根据需求自动选择合适技能")

if __name__ == "__main__":
    example_1()
