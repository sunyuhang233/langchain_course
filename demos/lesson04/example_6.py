"""
Lesson 04 - 示例 6：综合实战 - 智能客服系统
源文件: lesson04_prompts_and_middleware.py (example_6)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from langchain.agents.middleware import (
    before_agent,
    before_model,
    after_model,
    after_agent,
    wrap_model_call,
    wrap_tool_call,
    dynamic_prompt,
    ModelRequest,
    ModelResponse,
    AgentState,
)
from langgraph.runtime import Runtime
from typing import Any, Callable
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_6():
    """
    示例 6：综合实战 - 智能客服系统

    目标：综合运用提示词和中间件
    知识点：
      - @dynamic_prompt 动态提示词
      - @wrap_tool_call 工具监控
      - @before_model 消息限流
      - 完整的实战项目
    """
    print("\n===== 示例 6：综合实战 - 智能客服系统 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # @wrap_tool_call 装饰器
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 包装工具调用的中间件。在每个工具执行前后运行。
    #
    # request 参数：
    #   - request.tool_call: 工具调用信息（dict）
    #     包含 "name"（工具名）、"args"（参数）、"id"（调用ID）
    #
    # handler(request)：
    #   执行实际工具调用。必须调用，否则工具不会执行。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    from dataclasses import dataclass

    @dataclass
    class CustomerContext:
        """客户上下文。"""

        customer_type: str  # "vip", "regular"
        language: str = "zh"

    # 7. @dynamic_prompt - 动态生成提示词
    @dynamic_prompt
    def customer_service_prompt(request: ModelRequest) -> str:
        """生成客服提示词。"""
        customer_type = "regular"
        if request.runtime and request.runtime.context:
            customer_type = request.runtime.context.customer_type

        base_prompt = "你是一个专业的电商客服助手。"

        if customer_type == "vip":
            return f"""{base_prompt}
客户类型：VIP 客户
- 提供最优质的服务体验
- 使用尊敬的称呼（如"尊敬的 VIP 客户"）"""
        else:
            return f"""{base_prompt}
客户类型：普通客户
- 友好、专业地回答问题"""

    # 6. @wrap_tool_call - 包装工具调用
    @wrap_tool_call
    def monitor_tool_usage(request, handler: Callable[[Any], Any]) -> Any:
        """监控工具调用并记录日志。"""
        tool_name = request.tool_call.get("name", "unknown")
        print(f"[工具监控] 开始执行: {tool_name}")

        try:
            result = handler(request)
            print(f"[工具监控] 执行成功: {tool_name}")
            return result
        except Exception as e:
            print(f"[工具监控] 执行失败: {tool_name} - {e}")
            from langchain.messages import ToolMessage

            return ToolMessage(
                content=f"工具执行失败: {e}",
                tool_call_id=request.tool_call.get("id", ""),
            )

    @before_model
    def rate_limiter(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        """简单的消息限流。"""
        from langchain.messages import AIMessage

        if len(state["messages"]) > 15:
            return {
                "messages": [AIMessage("您的消息过于频繁，请稍后再试。")],
                "jump_to": "end",
            }
        return None

    @tool
    def query_order_status(order_id: str) -> str:
        """
        查询订单状态。
        参数: order_id - 订单编号
        返回: 订单状态信息
        """
        orders = {
            "ORD001": {"status": "已发货", "logistics": "顺丰 SF123456"},
            "ORD002": {"status": "处理中", "logistics": "待发货"},
        }
        order = orders.get(order_id)
        if not order:
            return f"未找到订单 {order_id}"
        return f"订单 {order_id}: {order['status']}, 物流: {order['logistics']}"

    @tool
    def get_discounts(customer_type: str = "regular") -> str:
        """
        查询当前优惠活动。
        参数: customer_type - 客户类型
        返回: 优惠活动列表
        """
        if customer_type == "vip":
            return "VIP 专属优惠：全场 8 折 + 免费包邮"
        return "当前活动：新用户注册立减 50 元，满 200 包邮"

    model = init_chat_model(
        "doubao-seed-2.0-lite",
        model_provider="openai",
        temperature=0.5
    )

    agent = create_agent(
        model=model,
        tools=[query_order_status, get_discounts],
        middleware=[customer_service_prompt, monitor_tool_usage, rate_limiter],
        context_schema=CustomerContext,
    )

    print("\n--- 测试 1：VIP 客户查询订单 ---")
    result1 = agent.invoke(
        {"messages": [("user", "帮我查一下订单 ORD001")]},
        config={"callbacks": [langfuse_handler]},
        context=CustomerContext(customer_type="vip"),
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：普通客户咨询优惠 ---")
    result2 = agent.invoke(
        {"messages": [("user", "有什么优惠活动吗？")]},
        config={"callbacks": [langfuse_handler]},
        context=CustomerContext(customer_type="regular"),
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_6()
