"""
Lesson 22 - 示例 2：多个专业化子代理
源文件: lesson22_deepagents_subagents.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from typing import Literal
from langchain.tools import tool
from deepagents import create_deep_agent, CompiledSubAgent
load_dotenv()
langfuse_handler = CallbackHandler()

@tool
def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
):
    """运行互联网搜索"""
    # 模拟搜索结果
    return f"搜索结果：关于 '{query}' 的前 {max_results} 条{topic}信息..."

@tool
def format_document(content: str) -> str:
    """格式化文档"""
    return f"格式化后的文档:\n{content}"

def example_2():
    """
    示例 2：多个专业化子代理

    目标：掌握多子代理协作模式
    知识点：
      - 配置多个专业化子代理
      - 不同子代理使用不同工具和模型
      - 主代理协调多子代理工作流
    """
    print("\n===== 示例 2：多个专业化子代理 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 模式：多子代理流水线
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 复杂任务可分解为多个阶段，每个阶段由专门子代理负责
    #
    # 典型流程：
    #   1. 数据收集子代理 → 收集原始数据
    #   2. 数据分析子代理 → 分析数据提取洞察
    #   3. 报告撰写子代理 → 生成最终报告
    #
    # 每个子代理：
    #   - 专注单一职责
    #   - 使用专用工具集
    #   - 可配置不同模型
    #   - 返回简洁结果
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 子代理 1：数据收集
    data_collector = {
        "name": "data-collector",
        "description": "从各种来源收集原始数据，包括网络搜索、API 调用、数据库查询",
        "system_prompt": """你是数据收集专家。你的职责：

1. 理解数据需求
2. 使用可用工具收集全面的数据
3. 整理和去重数据
4. 返回结构化数据摘要

不要分析数据，只负责收集。保持客观。""",
        "tools": [internet_search],
    }

    # 子代理 2：数据分析
    data_analyzer = {
        "name": "data-analyzer",
        "description": "分析收集到的数据，提取关键洞察和模式",
        "system_prompt": """你是数据分析专家。你的职责：

1. 理解数据收集结果
2. 使用统计工具分析数据
3. 识别模式、趋势、异常
4. 提取 3-5 个关键洞察

输出格式：
- 数据概览
- 关键发现（要点）
- 置信度评估""",
    }

    # 子代理 3：报告撰写
    report_writer = {
        "name": "report-writer",
        "description": "根据分析结果撰写专业报告和文档",
        "system_prompt": """你是专业报告撰写人。你的职责：

1. 理解数据分析结果
2. 使用格式化工具创建结构化报告
3. 确保逻辑清晰、语言专业
4. 包含执行摘要、详细分析、建议

输出格式：
- 执行摘要
- 详细分析
- 结论与建议""",
        "tools": [format_document],
    }

    subagents = [data_collector, data_analyzer, report_writer]

    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    agent = create_deep_agent(
        model=model,
        subagents=subagents,
        system_prompt="""你是数据分析项目协调员。
你的工作流程：
1. 理解用户需求
2. 委托 data-collector 收集数据
3. 委托 data-analyzer 分析数据
4. 委托 report-writer 撰写报告
5. 汇总并交付最终报告

保持专业、系统性的工作方式。""",
    )

    config = {"callbacks": [langfuse_handler]}

    # 测试：完整数据分析流程
    print("\n--- 测试：完整数据分析流程 ---")
    result = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    """帮我分析 AI 编程助手市场。
请按流程完成：
1. 收集市场数据
2. 分析竞争格局
3. 生成市场分析报告""",
                )
            ]
        },
        config=config,
    )

    print(f"\n市场分析报告:\n{result['messages'][-1].content[:600]}...")

if __name__ == "__main__":
    example_2()
