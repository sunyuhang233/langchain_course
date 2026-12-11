"""
Lesson 20 - 示例 4：内置子代理 task 工具
源文件: lesson20_deepagents_overview.py (example_4)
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

def example_4():
    """
    示例 4：内置子代理 task 工具

    目标：理解 Deep Agents 的子代理委托机制
    知识点：
      - task 工具的使用
      - 子代理上下文隔离
      - 结果汇总模式
    """
    print("\n===== 示例 4：内置子代理 task 工具 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # task: 深度 Agent 的子代理委托工具
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 这是 Deep Agents 的另一个核心特性。
    #
    # 工作原理：
    #   1. 主 Agent 调用 task 工具，传入子任务描述
    #   2. Deep Agents 框架自动 spawn 一个临时子代理
    #   3. 子代理在隔离上下文中执行任务
    #   4. 子代理返回简洁的结果报告
    #   5. 主 Agent 汇总多个子代理的结果
    #
    # 优势：
    #   - 上下文隔离：子代理的详细工具调用不污染主上下文
    #   - Token 优化：只返回最终报告，节省 token
    #   - 专业化：可为不同子任务配置不同提示词
    #   - 并行执行：多个子代理可同时运行
    #
    # 与 Lesson 15 的子代理对比：
    #   Lesson 15: 手动用@tool 包装子 agent.invoke()
    #   Deep Agents: 内置 task 工具，自动处理所有细节
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    agent = create_deep_agent(
        model=model,
        system_prompt="""你是一个研究协调员。
你内置了 task 工具，可以将专项研究委托给子代理。
子代理会返回简洁的报告，你负责汇总最终结果。""",
    )

    config = {"callbacks": [langfuse_handler]}

    # 演示：委托多个子代理进行专项研究
    print("\n--- 任务：协调多个子代理完成综合研究 ---")
    result = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    """帮我研究 AI 编程助手市场，请委托不同的子代理完成：
1. 一个子代理研究 GitHub Copilot 的功能和定价
2. 一个子代理研究 Cursor 的特点和用户评价
3. 一个子代理研究 Codeium 的商业模式

最后汇总成一份完整的市场分析报告。""",
                )
            ]
        },
        config=config,
    )

    print(f"\n市场分析报告（摘要）:\n{result['messages'][-1].content[:500]}...")

if __name__ == "__main__":
    example_4()
