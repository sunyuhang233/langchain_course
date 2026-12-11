"""
Lesson 23 - 示例 2：FilesystemBackend 加载技能
源文件: lesson23_deepagents_skills.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Any
from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from langchain.tools import tool
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from deepagents.backends.utils import create_file_data
load_dotenv()
langfuse_handler = CallbackHandler()

def example_2():
    """
    示例 2：FilesystemBackend 加载技能

    目标：掌握使用 FilesystemBackend 从本地磁盘加载技能
    知识点：
      - 创建技能目录结构
      - 配置 FilesystemBackend
      - 路径映射关系
    """
    print("\n===== 示例 2：FilesystemBackend 加载技能 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # FilesystemBackend 特点
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # FilesystemBackend 从本地磁盘加载技能文件。
    #
    # 特点：
    #   - 技能持久化在磁盘
    #   - 适合开发和测试
    #   - 技能文件放在文件系统中
    #   - 路径相对于 root_dir
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 实战场景：Python 开发助手技能库
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 目标：创建一套 Python 开发相关的完整技能
    #
    # 技能列表：
    #   1. python-docs - Python 官方文档查询
    #   2. pep-style - PEP 8 编码规范检查
    #   3. testing - 单元测试编写指导
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    import os

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 创建 Deep Agent 并使用技能库
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    demo_dir = os.getcwd()

    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    agent = create_deep_agent(
        model=model,
        backend=FilesystemBackend(root_dir=demo_dir, virtual_mode=True),
        skills=["/skills/"],
        system_prompt="""你是 Python 开发助手。
根据用户需求自动使用相应技能，提供专业、准确的指导。""",
    )

    config = {"callbacks": [langfuse_handler]}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试技能库
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- 测试 1：Python 文档查询技能 ---")
    result1 = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    """langchain 中的上下文管理器（context manager）是什么？如何使用？
    请使用技能获取准确信息。""",
                )
            ]
        },
        config=config,
    )
    print(f"\n回答:\n{result1['messages'][-1].content}")

    print("\n--- 测试 2：PEP 8 规范检查技能 ---")
    sample_code = """
def my_function( x,y ):
    result=x+y
    return result

class myClass:
    def My_Method(self):
        pass
"""
    result2 = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    f"""请检查这段代码的 PEP 8 规范问题：
    {sample_code}
    使用 技能提供专业建议。""",
                )
            ]
        },
        config=config,
    )
    print(f"\n回答:\n{result2['messages'][-1].content}")

    print("\n--- 测试 3：数据分析技能 ---")
    # 使用 data-analysis 技能进行数据分析
    result3 = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    """我有一组销售数据需要分析：
- 1 月：12000 元
- 2 月：15000 元
- 3 月：18000 元
- 4 月：22000 元
- 5 月：25000 元
- 6 月：28000 元

请使用 data-analysis 技能：
1. 计算月增长率和平均增长率
2. 分析销售趋势
3. 预测下半年销售情况
4. 给出可视化建议""",
                )
            ]
        },
        config=config,
    )
    print(f"\n回答:\n{result3['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
