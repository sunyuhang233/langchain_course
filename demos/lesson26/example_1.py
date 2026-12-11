"""
Lesson 26 - 示例 1：Langfuse 代码集成与基础追踪
源文件: lesson26_langfuse_observability_testing.py (example_1)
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

def example_1():
    """
    示例 1：Langfuse 代码集成与基础追踪

    目标：掌握 CallbackHandler 注入与自动追踪机制
    知识点：
      - 环境变量配置（LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_HOST）
      - CallbackHandler 初始化与注入
      - 自动追踪（Tracing）与 Span 生成
      - UI 侧操作说明（注释讲解）
    """
    print("\n===== 示例 1：Langfuse 集成与基础追踪 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 环境变量配置（.env 文件）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LANGFUSE_PUBLIC_KEY=pk-lf-xxx
    # LANGFUSE_SECRET_KEY=sk-lf-xxx
    # LANGFUSE_HOST=https://cloud.langfuse.com  # 或自建地址
    # 注意：初始化 CallbackHandler 前必须确保环境变量已加载

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 2. CallbackHandler 初始化
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # from langfuse.langchain import CallbackHandler
    # langfuse_handler = CallbackHandler()
    # 说明：Handler 会自动读取环境变量，建立与 Langfuse 的连接

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 3. 注入 Agent 调用
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # config = {"callbacks": [langfuse_handler]}
    # response = await agent.ainvoke({"messages": [...]}, config=config)
    # 说明：所有 LLM 调用、工具调用、节点执行都会自动记录为 Span

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 4. UI 侧操作指南（注释讲解）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # [Trace 查看]
    #   - 进入 Langfuse UI → Traces 面板
    #   - 按 session_id、user_id、name 过滤请求
    #   - 点击 Trace 查看完整调用链
    #
    # [Span 展开]
    #   - 时间线视图显示每个 Span 的起止时间
    #   - 展开 LLM Span 查看 prompt、completion、token 用量
    #   - 展开 Tool Span 查看输入参数与返回结果
    #
    # [Token 与成本]
    #   - UI 顶部显示总输入/输出 token
    #   - 支持按模型自动计算成本（需配置价格表）
    #   - 可导出 CSV 用于财务对账
    #
    # [Prompt 版本管理]
    #   - Templates 面板管理提示词模板
    #   - 每次调用自动关联 Prompt 版本
    #   - 支持在线对比不同版本的输出差异

    async def run_tracing_example():
        """演示 Langfuse 追踪注入"""
        from langfuse.langchain import CallbackHandler

        handler = CallbackHandler()
        agent = create_agent(model=model, tools=[])

        config = {"callbacks": [handler]}
        response = await agent.ainvoke(
            {"messages": [{"role": "user", "content": "用一句话解释可观测性"}]},
            config=config,
        )
        # 调用后自动在 Langfuse UI 生成 Trace
        print(f"✅ 追踪已上报，响应：{response['messages'][-1].content}")

    asyncio.run(run_tracing_example())

if __name__ == "__main__":
    example_1()
