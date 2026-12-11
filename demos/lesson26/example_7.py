"""
Lesson 26 - 示例 7：LangFuse 用户反馈收集
源文件: lesson26_langfuse_observability_testing.py (example_7)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os
import asyncio
load_dotenv()
model = init_chat_model("glm-5", model_provider="openai", temperature=0.3)

def example_7():
    """
    示例 7：LangFuse 用户反馈收集

    目标：掌握如何记录用户反馈（评分）
    知识点：
      - 创建 Trace
      - 记录评分 (Score)
      - 添加注释

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    LangFuse Score（评分）详解
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    在 LangFuse 中，Score 的核心含义是：对某一次 AI 回复（Trace）或某个步骤（Span）
    的质量进行量化评估。你可以把它理解为电商里的"用户评价"或"星级评分"。

    【Score 包含的核心要素】
    1. name (维度/名称)：
       - 描述评分的指标，如 'user_feedback'（用户反馈）、'toxicity'（毒性检测）、'latency'（延迟）
    2. value (数值)：
       - 具体的评分值，如 1.0（好评/满分）、0.0（差评/零分）、5（5星）、0.85（准确率）
    3. comment (备注/理由)：
       - 评分的理由或备注信息，如 "回答非常准确"、"包含敏感词"、"耗时太长"

    【Score 的三种主要来源】
    1. 用户反馈 (User Feedback)：
       - 用户在聊天界面点击"点赞（👍）"或"点踩（👎）"
       - 代码中通常表现为 value=1.0 (好评) 或 value=0.0 (差评)
    2. 自动化评估 (LLM-as-a-Judge)：
       - 使用更强的模型（如 GPT-4）给另一个模型的输出打分
       - 用于监控模型质量、对比 Prompt 版本效果
    3. 系统指标 (System Metrics)：
       - 记录非质量类的数值指标，如耗时 (Latency)、成本 (Cost)、Token 数
       - 用于性能监控和成本分析

    【Score 的用途】
    - 看大盘趋势：最近一周的用户满意度（点赞率）是上升还是下降？
    - 找坏案例 (Bad Cases)：快速筛选出所有 value=0.0 的 Trace，分析原因
    - 对比实验：修改 Prompt 后，新版本的平均分是否比旧版本高？
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """
    print("\n===== 示例 7：LangFuse 用户反馈收集 =====")

    try:
        from langfuse import Langfuse

        client = Langfuse()

        # 1. 先创建一个 Trace
        with client.start_as_current_observation(
            name="chat_response",
            as_type="span",
            input="你好，请介绍一下你自己",
            output="你好！我是一个 AI 助手，很高兴为你服务。",
        ) as span:
            trace_id = span.trace_id
            print(f"✓ 对话 Trace 已创建 (ID: {trace_id[:8]}...)")

        # 2. 模拟用户给出好评
        client.create_score(
            trace_id=trace_id,
            name="user_feedback",  # 评分维度：用户反馈
            value=0.9,  # 评分值：1.0 表示好评/满意，0.0 表示差评/不满意
            comment="回答准确，谢谢打分0.9！",  # 评分理由/备注
        )
        print(f"✓ 用户好评已记录")

        # 3. 模拟记录另一个 Trace 的差评
        with client.start_as_current_observation(
            name="chat_response_2", as_type="span", input="帮我写一段代码", output="抱歉，我无法完成该请求。"
        ) as span2:
            trace_id2 = span2.trace_id

        client.create_score(
            trace_id=trace_id2,
            name="user_feedback",  # 评分维度
            value=0.2,  # 评分值：0.0 表示差评
            comment="回答不完整，希望改进分数0.2",  # 评分理由
        )
        print(f"✓ 用户差评已记录")

    except Exception as e:
        print(f"⚠ 示例 7 执行失败：{e}")

if __name__ == "__main__":
    example_7()
