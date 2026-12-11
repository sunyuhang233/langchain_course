"""
Lesson 26 - 示例 4：综合实战 - Agent + Langfuse + 评估流水线
源文件: lesson26_langfuse_observability_testing.py (example_4)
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

def example_4():
    """
    示例 4：综合实战 - Agent + Langfuse + 评估流水线

    目标：将追踪、测试、评估整合为完整可观测工作流
    知识点：
      - Agent 创建与 Langfuse 注入
      - 自动化测试触发
      - 评估分数回传与 UI 关联
      - 完整工作流编排
    """
    print("\n===== 示例 4：综合实战 - 可观测工作流 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 完整工作流架构
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 开发阶段
    #    - 编写 Agent 逻辑与工具
    #    - 注入 CallbackHandler
    #    - 本地运行查看 Trace
    #
    # 2. 测试阶段
    #    - 运行单元测试覆盖边界
    #    - 运行集成测试验证流程
    #    - Mock 异常路径验证容错
    #
    # 3. 评估阶段
    #    - 批量请求生成 Trace
    #    - LLM-as-Judge 自动评分
    #    - 分数回传 Langfuse
    #    - UI 分析评分分布与瓶颈
    #
    # 4. 生产阶段
    #    - 持续追踪所有请求
    #    - 设置阈值告警（延迟/成本/错误率）
    #    - 定期导出评估报告

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码实现模板
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # from langfuse.langchain import CallbackHandler
    # from langfuse import Langfuse
    #
    # # 1. 初始化
    # handler = CallbackHandler()
    # lf_client = Langfuse()
    # agent = create_agent(model=model, tools=[...])
    #
    # # 2. 运行与追踪
    # config = {"callbacks": [handler]}
    # response = await agent.ainvoke(input_data, config=config)
    # trace_id = handler.get_trace_id()
    #
    # # 3. 自动评估
    # score = run_judge_eval(input_data, response)
    # lf_client.score(trace_id=trace_id, name="quality", value=score)
    #
    # # 4. UI 分析
    # # 登录 Langfuse → 查看 Trace → 过滤低分请求 → 优化 Prompt/工具

    print("✅ 可观测工作流核心闭环：")
    print("  代码注入 → 自动追踪 → 批量评估 → 分数回传 → UI 分析 → 迭代优化")
    print("💡 建议：将评估流水线接入 CI/CD，每次 PR 自动运行并生成对比报告")

if __name__ == "__main__":
    example_4()
