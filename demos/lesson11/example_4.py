"""
Lesson 11 - 示例 4：多节点流水线
源文件: lesson11_langgraph_basics.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from typing import TypedDict, Annotated, List
import operator
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_4():
    """
    示例 4：多节点流水线

    目标：构建多步骤处理流水线
    知识点：
      - 节点串联
      - 数据流转
      - 状态累积
    """
    print("\n===== 示例 4：多节点流水线 =====")

    class PipelineState(TypedDict):
        input_text: str
        processed_text: str
        summary: str

    # 节点 1：预处理
    def preprocess(state: PipelineState) -> dict:
        """预处理文本。"""
        text = state["input_text"]
        processed = text.strip().lower()
        print(f"[节点 1] 预处理: {state}")

        return {"processed_text": processed}

    # 节点 2：分析
    def analyze(state: PipelineState) -> dict:
        """分析文本。"""
        text = state["processed_text"]
        word_count = len(text.split())
        char_count = len(text)
        analysis = f"词数: {word_count}, 字符数: {char_count}"
        print(f"[节点 2] 分析完成: {state}")
        return {"summary": analysis}

    # 节点 3：生成报告
    def generate_report(state: PipelineState) -> dict:
        """生成最终报告。"""
        report = f"📊 文本分析报告:\n"
        report += f"原文: {state['input_text']}\n"
        report += f"处理后: {state['processed_text']}\n"
        report += f"统计: {state['summary']}"
        print(f"[节点 3] 报告生成完成{state}")
        return {"summary": report}

    # 构建图
    builder = StateGraph(PipelineState)

    builder.add_node("preprocess", preprocess)
    builder.add_node("analyze", analyze)
    builder.add_node("report", generate_report)

    builder.add_edge(START, "preprocess")
    builder.add_edge("preprocess", "analyze")
    builder.add_edge("analyze", "report")
    builder.add_edge("report", END)

    graph = builder.compile()

    # 运行
    print("\n--- 测试流水线 ---")
    result = graph.invoke(
        {"input_text": "  Hello World! This is a LangGraph Tutorial  ", "processed_text": "", "summary": ""},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"\n{result['summary']}")

if __name__ == "__main__":
    example_4()
