"""
Lesson 26 - 示例 3：评估系统（轨迹匹配 / LLM-as-Judge / 结果回传）
源文件: lesson26_langfuse_observability_testing.py (example_3)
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

def example_3():
    """
    示例 3：评估系统（轨迹匹配 / LLM-as-Judge / 结果回传）

    目标：掌握 Agent 输出的自动化评估方法
    知识点：
      - 轨迹匹配评估（严格/无序/子集）
      - LLM-as-Judge 评估脚本编写
      - 评估分数结构化回传 Langfuse
    """
    print("\n===== 示例 3：评估系统 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 轨迹匹配评估（Trajectory Matching）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 目标：验证 Agent 执行路径是否符合预期
    # 适用场景：工具调用顺序、节点跳转逻辑
    #
    # 匹配模式：
    # - 严格匹配：工具调用顺序必须完全一致
    #   expected: ["search", "filter", "summarize"]
    #   actual:   ["search", "filter", "summarize"] → ✅
    #
    # - 无序匹配：工具集合相同即可，忽略顺序
    #   expected: ["search", "summarize"]
    #   actual:   ["summarize", "search"] → ✅
    #
    # - 子集匹配：实际调用包含预期工具即可
    #   expected: ["search"]
    #   actual:   ["search", "translate", "summarize"] → ✅

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 2. LLM-as-Judge 评估
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 目标：用 LLM 评估输出质量（准确性、相关性、安全性）
    # 核心结构：
    #   - 评估 Prompt：定义评分标准与输出格式
    #   - 输入：原始问题 + Agent 响应 + 参考答案（可选）
    #   - 输出：JSON 格式分数与理由
    #
    # 示例评估 Prompt：
    # """
    # 你是一个 AI 输出质量评估器。请根据以下标准评分（1-5）：
    # 1. 准确性：回答是否事实正确
    # 2. 相关性：是否直接回答问题
    # 3. 完整性：是否覆盖所有子问题
    # 输出格式：{"accuracy": 4, "relevance": 5, "completeness": 3, "reason": "..."}
    # """

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 3. 评估结果回传 Langfuse
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 目标：将评估分数关联到对应 Trace，便于 UI 分析
    # 方法：使用 langfuse 客户端的 score 接口
    #
    # from langfuse import Langfuse
    # langfuse_client = Langfuse()
    #
    # # 在回调中获取 trace_id
    # trace_id = handler.get_trace_id()
    #
    # # 上传评估分数
    # langfuse_client.score(
    #     trace_id=trace_id,
    #     name="accuracy",
    #     value=4,
    #     comment="事实准确，但缺少引用来源"
    # )
    #
    # UI 效果：
    # - Trace 详情页显示自定义评分
    # - 支持按评分过滤 Trace
    # - 可生成评分分布图表与趋势分析

    async def run_eval_example():
        """演示 LLM-as-Judge 评估流程"""
        from langchain.chat_models import init_chat_model
        from langchain_core.prompts import ChatPromptTemplate
        import json
        from langfuse.langchain import CallbackHandler

        config = {"callbacks": [CallbackHandler()]}

        judge_model = init_chat_model("glm-5", model_provider="openai", temperature=0.0)

        eval_prompt = ChatPromptTemplate.from_messages(
            [
                ("system", "你是一个严格的 AI 输出评估器。仅输出 JSON，不要解释。"),
                (
                    "human",
                    """
问题：{question}
回答：{answer}
请评估准确性(1-5)和相关性(1-5)，输出格式：{{\"accuracy\": N, \"relevance\": N, \"reason\": \"简短理由\"}}
            """,
                ),
            ]
        )

        eval_chain = eval_prompt | judge_model
        result = await eval_chain.ainvoke(
            {
                "question": "解释 LangGraph 的状态图是什么？",
                "answer": "LangGraph 的状态图是一种有向图，节点表示处理步骤，边表示控制流，状态在节点间传递。",
            },
            config=config,
        )

        try:
            score_data = json.loads(result.content)
            print(f"📊 评估结果：{score_data}")
        except json.JSONDecodeError:
            print(f"⚠️ 评估输出非 JSON：{result.content}")

    asyncio.run(run_eval_example())

if __name__ == "__main__":
    example_3()
