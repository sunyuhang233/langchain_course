"""
Lesson 05 - 示例 5：综合实战 - 研究助手 Agent
源文件: lesson05_agent_basics.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from typing import Any
from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from langchain.agents.middleware import AgentState, Runtime
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_5():
    """
    示例 5：综合实战 - 研究助手 Agent

    目标：创建完整的研究助手 Agent
    知识点：
      - 多工具协作
      - 状态管理
      - 错误处理
      - 完整的 ReAct 流程
    """
    print("\n===== 示例 5：综合实战 - 研究助手 Agent =====")

    # 工具 1：文献搜索
    @tool
    def search_papers(topic: str, year: int = 2024) -> str:
        """
        搜索学术论文。

        参数:
            topic: 研究主题
            year: 发表年份

        返回:
            论文列表
        """
        papers = {
            "AI": ["GPT-4 技术报告 (2024)", "LLaMA 3: 开放语言模型 (2024)", "多模态学习综述 (2024)"],
            "机器学习": ["深度学习优化方法 (2024)", "强化学习新进展 (2024)"],
        }
        results = papers.get(topic, ["暂无相关论文"])
        return f"{year} 年关于 '{topic}' 的论文:\n" + "\n".join(f"- {p}" for p in results)

    # 工具 2：数据分析
    @tool
    def analyze_data(metric: str, data: str) -> str:
        """
        分析数据指标。

        参数:
            metric: 分析指标（如 "平均值"、"最大值"）
            data: 数据（逗号分隔的数字）

        返回:
            分析结果
        """
        try:
            numbers = [float(x.strip()) for x in data.split(",")]
            if metric == "平均值":
                return f"平均值: {sum(numbers) / len(numbers):.2f}"
            elif metric == "最大值":
                return f"最大值: {max(numbers)}"
            elif metric == "最小值":
                return f"最小值: {min(numbers)}"
            else:
                return f"不支持的指标: {metric}"
        except Exception:
            return "数据格式错误"

    # 工具 3：生成摘要
    @tool
    def generate_summary(text: str, max_length: int = 100) -> str:
        """
        生成文本摘要。

        参数:
            text: 原文内容
            max_length: 最大长度

        返回:
            摘要文本
        """
        if len(text) <= max_length:
            return text
        return text[:max_length] + "..."

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3, max_tokens=800)

    agent = create_agent(
        model=model,
        tools=[search_papers, analyze_data, generate_summary],
        system_prompt="""你是一个学术研究助手，可以：
- 搜索学术论文
- 分析实验数据
- 生成研究摘要

请根据用户需求，选择合适的工具完成研究任务。""",
    )

    # 测试场景 1：文献搜索
    print("\n--- 测试 1：文献搜索 ---")
    result1 = agent.invoke(
        {"messages": [("user", "搜索一下 2024 年关于 AI 的论文")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"AI: {result1['messages'][-1].content}")

    # 测试场景 2：数据分析
    print("\n--- 测试 2：数据分析 ---")
    result2 = agent.invoke(
        {"messages": [("user", "帮我分析这组数据的平均值：10, 20, 30, 40, 50")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
