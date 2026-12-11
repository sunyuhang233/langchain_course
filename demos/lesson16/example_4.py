"""
Lesson 16 - 示例 4：多阶段处理流程 - 三种分类方式对比-结构化输出
源文件: lesson16_multi_agent_handoffs.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()
from langgraph.graph import START
from pydantic import BaseModel, Field
from typing import Literal, Optional

class RequestCategory(BaseModel):
    """用户请求分类结果（强制五选一）。"""

    category: Literal["refund", "exchange", "inquiry", "complaint", "technical"] = Field(
        description="请求类别，必须是以下之一"
    )
    confidence: float = Field(description="分类置信度", ge=0.0, le=1.0)
    reason: str = Field(description="分类理由")
    order_id: Optional[str] = Field(default=None, description="订单 ID")

def example_4():
    """
    示例 4：多阶段处理流程 - 三种分类方式对比-结构化输出

    目标：对比三种实现强制分类的方法
    知识点：
      - 方式 1：关键词匹配（无结构化约束）
      - 方式 2：response_format 参数（create_agent 原生支持）
      - 方式 3：with_structured_output（模型层约束）
      - Checkpointer 状态记忆
    """
    print("\n===== 示例 4：三种分类方式对比 =====")

    from langgraph.checkpoint.memory import InMemorySaver

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)
    checkpointer = InMemorySaver()

    # ═════════════════════════════════════════════════════════
    # 方式 1：关键词匹配（无结构化约束）
    # ═════════════════════════════════════════════════════════
    @tool
    def classify_by_keywords(request: str) -> str:
        """使用关键词匹配分类（传统方式）。"""
        keywords_map = {
            "refund": ["退款", "退货", "退钱", "返款"],
            "exchange": ["换货", "换色", "换码", "更换"],
            "inquiry": ["咨询", "请问", "了解", "政策"],
            "complaint": ["投诉", "举报", "不满", "太差"],
            "technical": ["故障", "错误", "登录不了", "系统"],
        }
        for cat, kws in keywords_map.items():
            for kw in kws:
                if kw in request:
                    return f'{{"category": "{cat}", "method": "keywords"}}'
        return f'{{"category": "inquiry", "method": "default"}}'

    agent_keywords = create_agent(
        model=model,
        tools=[classify_by_keywords],
        system_prompt="你是关键词分类器，使用 classify_by_keywords 工具进行分类。",
        checkpointer=checkpointer,
    )

    # ═════════════════════════════════════════════════════════
    # 方式 2：response_format 参数（create_agent 原生支持）
    # ═════════════════════════════════════════════════════════
    agent_response_format = create_agent(
        model=model,
        response_format=RequestCategory,  # 直接传入 Pydantic 模型
        system_prompt="""你是 response_format 分类器，必须输出 RequestCategory 结构。

分类类别：
- refund: 退款请求
- exchange: 换货请求
- inquiry: 咨询请求
- complaint: 投诉请求
- technical: 故障报告""",
        checkpointer=checkpointer,
    )

    # ═════════════════════════════════════════════════════════
    # 方式 3：with_structured_output（模型层约束）
    # ═════════════════════════════════════════════════════════
    # 注意：with_structured_output 返回的是 Pydantic 对象，不是 AIMessage
    # 因此不能直接用于 create_agent（agent 需要 AIMessage 格式）
    # 正确用法：直接调用 structured_model，不通过 create_agent
    structured_model = model.with_structured_output(RequestCategory)

    # 为方式 3 准备系统提示词
    structured_system_prompt = """你是 with_structured_output 分类器，输出自动符合 RequestCategory 结构。

分类类别：
- refund: 退款请求
- exchange: 换货请求
- inquiry: 咨询请求
- complaint: 投诉请求
- technical: 故障报告"""

    # ═════════════════════════════════════════════════════════
    # 三种方式对比测试
    # ═════════════════════════════════════════════════════════
    test_requests = [
        ("我想退款，订单 ORD200 质量有问题", "refund"),
        ("我想换货，把 ORD300 换成蓝色", "exchange"),
        ("请问退货政策是怎样的？", "inquiry"),
        ("我要投诉，客服态度太差！", "complaint"),
        ("我的账户登录不了，显示错误 E001", "technical"),
    ]

    print("\n" + "=" * 70)
    print("方式 1：关键词匹配（无结构化约束）")
    print("=" * 70)

    # 方式 1 也需要 config（因为使用了 checkpointer）
    test_config_1 = {"configurable": {"thread_id": "test-keywords-001"}, "callbacks": [langfuse_handler]}
    test_config_2 = {"configurable": {"thread_id": "test-response-format-001"}, "callbacks": [langfuse_handler]}
    # 方式 3 不需要 config（直接调用模型，不使用 agent 框架）

    for req, expected in test_requests:
        result = agent_keywords.invoke({"messages": [("user", f"请分类：{req}")]}, config=test_config_1)
        # 从 ToolMessage 中提取结果
        print(f"请求：{req}")
        print(f"预期：{expected}, 结果：需要解析工具输出")

    print("\n" + "=" * 70)
    print("方式 2：response_format 参数（推荐）")
    print("=" * 70)
    print("特点：create_agent(model=model, response_format=RequestCategory)")
    print()

    for req, expected in test_requests:
        result = agent_response_format.invoke({"messages": [("user", f"请分类：{req}")]}, config=test_config_2)
        # response_format 的输出在 AIMessage 中
        last_msg = result["messages"][-1]
        print(f"请求：{req}")
        print(f"预期：{expected}")
        # 结构化输出可能是 content 中的 JSON 或直接是对象
        if hasattr(last_msg, "content"):
            print(f"输出：{last_msg.content}...")
        print()

    print("\n" + "=" * 70)
    print("方式 3：with_structured_output")
    print("=" * 70)
    print("特点：model.with_structured_output(RequestCategory) - 直接调用，不通过 create_agent")
    print()

    for req, expected in test_requests:
        # 注意：with_structured_output 返回 Pydantic 对象，不是 AIMessage
        # 因此直接调用模型，不使用 agent 框架
        result = structured_model.invoke(f"{structured_system_prompt}\n\n请分类：{req}")
        print(f"请求：{req}")
        print(f"预期：{expected}")
        # result 直接是 RequestCategory 对象
        print(f"类别：{result.category}, 置信度：{result.confidence}")
        print(f"理由：{result.reason}")
        print()

    # ═════════════════════════════════════════════════════════
    # 总结对比
    # ═════════════════════════════════════════════════════════
    print("\n" + "═" * 70)
    print("三种方式对比总结")
    print("═" * 70)
    print(
        """
┌─────────────────────┬──────────────┬─────────────────┬──────────────┐
│       方式          │  强制约束力   │    代码复杂度    │   推荐场景   │
├─────────────────────┼──────────────┼─────────────────┼──────────────┤
│ 方式 1: 关键词匹配   │  ★☆☆☆☆      │   简单          │   简单规则   │
│                     │ (无强制)      │                 │   快速原型   │
├─────────────────────┼──────────────┼─────────────────┼──────────────┤
│ 方式 2: response_   │  ★★★☆☆      │   最简单        │   推荐默认   │
│        format       │ (LLM 层面)    │   (一行参数)     │   Agent场景 │
├─────────────────────┼──────────────┼─────────────────┼──────────────┤
│ 方式 3: with_       │  ★★★★☆      │   中等          │   精确控制   │
│        structured_  │ (模型层面)    │   (直接调用)     │   非Agent    │
│        output       │              │                 │              │
└─────────────────────┴──────────────┴─────────────────┴──────────────┘

⚠️ 重要提示：
方式 3 (with_structured_output) 返回的是 Pydantic 对象，不是 AIMessage
因此不能直接用于 create_agent！如果需要在 Agent 中使用结构化输出，
请使用方式 2 (response_format)。

核心代码对比：
─────────────────────────────────────────────────────────────────
方式 1（关键词）:
    @tool
    def classify(request: str) -> str:
        if "退款" in request: return "refund"
        ...

方式 2（response_format）: ★ 推荐（适用于 Agent）
    agent = create_agent(
        model=model,
        response_format=RequestCategory,  # ← 只需一个参数
        system_prompt="..."
    )

方式 3（with_structured_output）: ★ 适用于非 Agent 场景
    structured_model = model.with_structured_output(RequestCategory)
    # 直接调用，返回 Pydantic 对象
    result = structured_model.invoke("请分类：...")
    print(result.category)  # 直接访问属性
─────────────────────────────────────────────────────────────────
"""
    )

if __name__ == "__main__":
    example_4()
