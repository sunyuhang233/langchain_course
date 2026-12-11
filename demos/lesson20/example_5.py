"""
Lesson 20 - 示例 5：综合实战 - 完整 Deep Agent 工作流
源文件: lesson20_deepagents_overview.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from deepagents import create_deep_agent
load_dotenv()
langfuse_handler = CallbackHandler()

def example_5():
    """
    示例 5：综合实战 - 完整 Deep Agent 工作流

    目标：综合运用所有 Deep Agents 能力
    知识点：
      - 文件系统 + 规划 + 子代理协同
      - 完整的研究到报告流程
      - Langfuse 追踪观察
    """
    print("\n===== 示例 5：综合实战 - 完整 Deep Agent 工作流 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 综合实战：模拟真实工作场景
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景：技术选型报告
    #
    # 流程：
    #   1. 使用 write_todos 分解任务
    #   2. 使用 task 委托子代理研究各方案
    #   3. 使用 write_file 保存研究笔记
    #   4. 使用 read_file 回顾已有资料
    #   5. 最终汇总生成报告
    #
    # 这正是 Deep Agents 的核心价值：
    #   处理需要多步骤、多工具协作的复杂任务
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建 Checkpointer，跨 invoke 保持完整工作流状态

    agent = create_deep_agent(
        model=model,
        system_prompt="""你是一个技术顾问助手。
你的工作流程：
1. 使用 write_todos 分解复杂任务
2. 使用 task 委托子代理进行专项研究
3. 使用 write_file 保存重要研究资料
4. 最终汇总生成结构化报告

请保持专业、系统性的工作方式。""",
    )

    config = {"callbacks": [langfuse_handler]}

    # 完整任务：技术选型研究
    print("\n--- 启动完整工作流：向量数据库选型研究 ---")
    result = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    """帮我做一次向量数据库的技术选型研究。

背景：我们需要为一个新的 RAG 项目选择向量数据库。
候选方案：Milvus、Chroma、Qdrant、Pinecone。

请完成以下工作：
1. 分解研究任务
2. 委托子代理研究每个数据库的特点
3. 保存研究笔记
4. 生成一份包含对比表格的选型报告

报告应包括：核心特性、性能对比、成本分析、最终推荐。""",
                )
            ]
        },
        config=config,
    )

    print(f"\n技术选型报告:\n{result['messages'][-1].content}")
    print("\n" + "=" * 60)
    print("Deep Agent 完整工作流执行完成！")
    print("=" * 60)

if __name__ == "__main__":
    example_5()
