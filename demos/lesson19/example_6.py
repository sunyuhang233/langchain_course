"""
Lesson 19 - 示例：使用 LangGraph StateGraph 显式构建工作流
源文件: lesson19_multi_agent_workflow.py (example_6)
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

def example_6():
    """
    示例：使用 LangGraph StateGraph 显式构建工作流

    目标：掌握 LangGraph 的核心 API
    知识点：
      - StateGraph 的定义与使用
      - START、END、条件边
      - 节点函数与状态传递
      - 条件路由
    """
    print("\n===== 补充示例：使用 LangGraph StateGraph 构建自定义工作流 =====")

    from langgraph.graph import StateGraph, START, END
    from typing import TypedDict, List
    from langchain.agents import create_agent
    from langchain.tools import tool
    import json

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 定义状态 schema
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    class WorkflowState(TypedDict):
        """
        工作流状态定义。
        每个字段代表工作流中的一个数据槽。
        """

        user_input: str  # 用户输入
        classification: str  # 分类结果
        processed_result: str  # 处理结果
        messages: List[str]  # 执行日志
        quality_score: float  # 质量评分
        final_output: str  # 最终输出

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 2. 定义工具
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    @tool
    def classify_input(text: str) -> str:
        """分类用户输入类型。"""
        if any(kw in text for kw in ["数据", "分析", "统计"]):
            return "data_analysis"
        elif any(kw in text for kw in ["文章", "写作", "文案"]):
            return "content_creation"
        elif any(kw in text for kw in ["审核", "检查", "质量"]):
            return "quality_check"
        else:
            return "general"

    @tool
    def process_data_analysis(query: str) -> str:
        """执行数据分析。"""
        return json.dumps(
            {
                "type": "数据分析",
                "summary": f"分析请求：{query[:50]}...",
                "metrics": {"completeness": 0.95, "accuracy": 0.98},
            },
            ensure_ascii=False,
        )

    @tool
    def process_content_creation(query: str) -> str:
        """执行内容创作。"""
        return json.dumps(
            {
                "type": "内容创作",
                "summary": f"创作请求：{query[:50]}...",
                "quality": "high",
            },
            ensure_ascii=False,
        )

    @tool
    def process_quality_check(query: str) -> str:
        """执行质量检查。"""
        return json.dumps(
            {
                "type": "质量检查",
                "summary": f"检查请求：{query[:50]}...",
                "passed": True,
                "score": 0.92,
            },
            ensure_ascii=False,
        )

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 3. 定义节点函数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def classify_node(state: WorkflowState) -> dict:
        """
        分类节点：分析用户输入并分类。
        节点函数接收当前状态，返回状态更新。
        """
        print(f"  [分类节点] 分析输入：{state['user_input'][:30]}...")

        result = classify_input.invoke(state["user_input"])
        classification = result

        return {
            "classification": classification,
            "messages": state.get("messages", []) + [f"分类完成：{classification}"],
        }

    def data_analysis_node(state: WorkflowState) -> dict:
        """数据分析节点。"""
        print(f"  [数据分析节点] 处理：{state['user_input'][:30]}...")

        result = process_data_analysis.invoke(state["user_input"])

        return {
            "processed_result": result,
            "quality_score": 0.95,
            "messages": state.get("messages", []) + ["数据分析完成"],
        }

    def content_creation_node(state: WorkflowState) -> dict:
        """内容创作节点。"""
        print(f"  [内容创作节点] 处理：{state['user_input'][:30]}...")

        result = process_content_creation.invoke(state["user_input"])

        return {
            "processed_result": result,
            "quality_score": 0.88,
            "messages": state.get("messages", []) + ["内容创作完成"],
        }

    def quality_check_node(state: WorkflowState) -> dict:
        """质量检查节点。"""
        print(f"  [质量检查节点] 处理：{state['user_input'][:30]}...")

        result = process_quality_check.invoke(state["user_input"])

        return {
            "processed_result": result,
            "quality_score": 0.92,
            "messages": state.get("messages", []) + ["质量检查完成"],
        }

    def general_node(state: WorkflowState) -> dict:
        """通用处理节点。"""
        print(f"  [通用节点] 处理：{state['user_input'][:30]}...")

        return {
            "processed_result": f"通用处理：{state['user_input']}",
            "quality_score": 0.75,
            "messages": state.get("messages", []) + ["通用处理完成"],
        }

    def generate_output_node(state: WorkflowState) -> dict:
        """生成最终输出节点。"""
        print("  [输出节点] 生成最终报告...")

        output = f"""
        ═══════════════════════════════════════
        工作流执行完成
        ═══════════════════════════════════════
        分类：{state['classification']}
        质量评分：{state['quality_score']:.2f}
        处理结果：{state['processed_result'][:100]}...
        执行步骤：{len(state.get('messages', []))}
        ═══════════════════════════════════════
        """

        return {"final_output": output}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 4. 定义条件路由函数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    def route_by_classification(state: WorkflowState) -> str:
        """根据分类结果路由到不同节点。"""
        classification = state.get("classification", "general")

        if classification == "data_analysis":
            return "data_analysis"
        elif classification == "content_creation":
            return "content_creation"
        elif classification == "quality_check":
            return "quality_check"
        else:
            return "general"

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 5. 构建 StateGraph
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 构建 StateGraph ---")

    # 创建图构建器
    workflow = StateGraph(WorkflowState)

    # 添加节点
    workflow.add_node("classify", classify_node)
    workflow.add_node("data_analysis", data_analysis_node)
    workflow.add_node("content_creation", content_creation_node)
    workflow.add_node("quality_check", quality_check_node)
    workflow.add_node("general", general_node)
    workflow.add_node("generate_output", generate_output_node)

    # 添加起始边：从 START 到分类节点
    workflow.add_edge(START, "classify")

    # 添加条件边：根据分类结果路由到不同节点
    workflow.add_conditional_edges(
        "classify",  # 源节点
        route_by_classification,  # 路由函数
        [  # 可能的目标节点
            "data_analysis",
            "content_creation",
            "quality_check",
            "general",
        ],
    )

    # 添加处理节点到输出的边
    workflow.add_edge("data_analysis", "generate_output")
    workflow.add_edge("content_creation", "generate_output")
    workflow.add_edge("quality_check", "generate_output")
    workflow.add_edge("general", "generate_output")

    # 添加结束边：从输出节点到 END
    workflow.add_edge("generate_output", END)

    # 编译图
    app = workflow.compile()

    print("StateGraph 构建完成！")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 6. 执行工作流
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 执行工作流演示 ---")

    # 测试用例 1：数据分析
    print("\n[测试 1] 数据分析请求")
    result1 = app.invoke(
        {
            "user_input": "帮我分析一下这组销售数据",
            "messages": [],
        }
    )
    print(f"最终输出:\n{result1['final_output']}")

    # 测试用例 2：内容创作
    print("\n[测试 2] 内容创作请求")
    result2 = app.invoke(
        {
            "user_input": "帮我写一篇产品发布的文章",
            "messages": [],
        }
    )
    print(f"最终输出:\n{result2['final_output']}")

    # 测试用例 3：质量检查
    print("\n[测试 3] 质量检查请求")
    result3 = app.invoke(
        {
            "user_input": "帮我检查一下这个文档的质量",
            "messages": [],
        }
    )
    print(f"最终输出:\n{result3['final_output']}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # StateGraph 核心概念总结
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n" + "=" * 60)
    print("StateGraph 核心概念总结")
    print("=" * 60)
    print(
        """
    1. StateGraph 构建步骤

       workflow = StateGraph(StateSchema)     # 创建图
       workflow.add_node("name", function)    # 添加节点
       workflow.add_edge(START, "name")       # 添加起始边
       workflow.add_edge("name", END)         # 添加结束边
       workflow.add_conditional_edges(...)    # 添加条件边
       app = workflow.compile()               # 编译

    2. 节点函数签名

       def node_function(state: StateSchema) -> dict:
           # 处理逻辑
           return {"field": value}  # 返回状态更新

    3. 条件路由

       def route_function(state: StateSchema) -> str:
           return "target_node_name"

       workflow.add_conditional_edges(
           "source_node",
           route_function,
           ["possible_target_1", "possible_target_2"],
       )

    4. 特殊节点

       START  - 图的入口
       END    - 图的出口
       只能用于 add_edge() 的第一个或第二个参数

    5. 与 Agent 对比

       ┌─────────────┬──────────────────────┬──────────────────────┐
       │   特性      │    create_agent      │   StateGraph         │
       ├─────────────┼──────────────────────┼──────────────────────┤
       │ 控制粒度    │ LLM 决定工具调用      │ 代码显式控制流程     │
       │ 确定性      │ 低（LLM 可能变化）    │ 高（固定流程）       │
       │ 适用场景    │ 开放式任务            │ 有明确步骤的任务     │
       │ 调试难度    │ 较难                  │ 较易                 │
       └─────────────┴──────────────────────┴──────────────────────┘
    """
    )

if __name__ == "__main__":
    example_6()
