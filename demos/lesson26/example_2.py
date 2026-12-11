"""
Lesson 26 - 示例 2：测试策略（单元测试 / 集成测试 / Mock）
源文件: lesson26_langfuse_observability_testing.py (example_2)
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

def example_2():
    """
    示例 2：测试策略（单元测试 / 集成测试 / Mock）

    目标：掌握 Agent 测试的三种核心模式
    知识点：
      - 单元测试：节点/工具/路由逻辑隔离测试
      - 集成测试：端到端流程与多 Agent 协作
      - Mock 外部依赖：避免测试依赖真实 API
    """
    print("\n===== 示例 2：测试策略 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 单元测试（Unit Tests）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 目标：验证单个组件逻辑，不依赖外部服务
    # 适用场景：工具函数、路由判断、状态转换
    #
    # 示例结构：
    # def test_calculator_tool():
    #     result = calculator_tool.invoke("2 + 2")
    #     assert result == "4"
    #
    # def test_router_logic():
    #     state = {"query": "退款", "history": []}
    #     next_node = route_query(state)
    #     assert next_node == "billing_agent"

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 2. 集成测试（Integration Tests）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 目标：验证完整工作流，允许调用真实 LLM 或本地服务
    # 适用场景：端到端流程、多 Agent 协作、工具链调用
    #
    # 示例结构：
    # async def test_full_rag_pipeline():
    #     agent = create_rag_agent()
    #     result = await agent.ainvoke({"messages": [{"role": "user", "content": "文档中关于X的定义"}]})
    #     assert "定义" in result["messages"][-1].content
    #     assert len(result["messages"]) > 2  # 确保经历了检索+生成

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 3. Mock 外部依赖
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 目标：隔离不可控因素（网络、API 限流、成本）
    # 适用场景：测试异常分支、模拟超时、验证重试逻辑
    #
    # 常用 Mock 方式：
    # from unittest.mock import patch, AsyncMock
    #
    # # Mock LLM 响应
    # with patch("langchain.chat_models.ChatOpenAI.invoke", return_value=fake_response):
    #     result = agent.invoke(input_data)
    #
    # # Mock 工具调用失败
    # with patch("my_tools.search_api", side_effect=ConnectionError):
    #     result = agent.invoke(input_data)
    #     assert result["status"] == "fallback_triggered"
    #
    # # Mock 异步工具
    # async def mock_tool(*args, **kwargs):
    #     return {"data": "mocked", "source": "test"}
    # with patch("my_tools.async_fetch", new=mock_tool):
    #     ...

    print("💡 测试策略核心原则：")
    print("  1. 单元测试覆盖边界条件与异常路径")
    print("  2. 集成测试验证真实工作流（建议限流运行）")
    print("  3. Mock 用于隔离外部依赖，确保测试确定性")
    print("  4. 所有测试应支持 CI/CD 自动化执行")

if __name__ == "__main__":
    example_2()
