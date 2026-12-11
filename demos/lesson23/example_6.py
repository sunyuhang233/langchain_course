"""
Lesson 23 - 示例 6：Skills 继承规则 - 主代理与子代理的技能分配
源文件: lesson23_deepagents_skills.py (example_6)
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

def example_6():
    """
    示例 6：Skills 继承规则 - 主代理与子代理的技能分配

    目标：理解主代理和子代理之间的 Skills 继承关系
    知识点：
      - 主代理和 GP 子代理共享 skills
      - 自定义子代理只使用自己的 skills
      - 技能隔离的必要性
    """
    print("\n===== 示例 6：Skills 继承规则 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Skills 继承规则核心概念
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Deep Agents 的 Skills 继承遵循以下规则：
    #
    # ┌───────────────────────────────────────────────────────────────┐
    # │ Skills 继承规则                                                │
    # ├───────────────────────────────────────────────────────────────┤
    # │                                                               │
    # │  主代理 (Main Agent)                                          │
    # │    └── skills=["/skills/main/"]                               │
    # │        └── 可用技能: main skill                               │
    # │                                                               │
    # │  通用子代理 (GP Subagent)                                      │
    # │    └── 自动继承主代理的 skills                                │
    # │        └── 可用技能: main skill ← 自动继承                    │
    # │                                                               │
    # │  自定义子代理 (Custom Subagent)                                │
    # │    └── skills=["/skills/research/", "/skills/web-search/"]    │
    # │        └── 可用技能: research, web-search ← 独立配置          │
    # │        └── 不继承主代理的 skills                              │
    # │                                                               │
    # └───────────────────────────────────────────────────────────────┘
    #
    # 关键点：
    #   1. GP 子代理自动继承主代理的 skills（无需显式配置）
    #   2. 自定义子代理只使用自己配置的 skills（不继承）
    #   3. 技能隔离确保专业化分工，避免技能污染
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    from deepagents import create_deep_agent
    from langchain.chat_models import init_chat_model
    from langchain.tools import tool

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 定义工具
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 配置子代理：带有独立 skills
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 研究子代理有自己的技能集，不继承主代理的 skills
    #
    # 重要：子代理的 skills 路径格式
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # skills 参数应该是包含技能的父目录路径
    # SkillsMiddleware.before_agent 会扫描这些目录下的 SKILL.md
    #
    # 正确格式（每个路径是一个技能目录）：
    #   skills=["/skills/weather/", "/skills/calculator/"]
    #   扫描 → /skills/weather/SKILL.md 和 /skills/calculator/SKILL.md
    #
    # 注意：子代理 SkillsMiddleware 使用主代理的 backend
    # 所以路径映射依赖于主代理的 backend 配置
    #
    # 如果主代理 backend=FilesystemBackend(root_dir=dir)：
    #   /skills/weather/SKILL.md → {dir}/skills/weather/SKILL.md ✓
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    research_subagent = {
        "name": "researcher",
        "description": "Research assistant with specialized skills",
        "system_prompt": "You are a researcher with weather and calculator skills.",
        "skills": ["/skills-sub/"],  # 子代理专属技能
    }

    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    # 方式1：root_dir 指向工作目录，skills 虚拟路径匹配目录结构
    dir = os.getcwd()
    dir_skills = os.path.join(dir, "skills")

    agent = create_deep_agent(
        model=model,
        skills=["/skills/"],  # 虚拟路径前缀，映射到 {dir}/skills/
        subagents=[research_subagent],  # 研究子代理只使用自己的技能
        backend=FilesystemBackend(root_dir=dir, virtual_mode=True),
        # 这样 SkillsMiddleware.before_agent 执行时：
        # backend.glob_info("**/SKILL.md", path="/skills/")
        # → 扫描 {dir}/skills/ 目录 → 找到 weather/SKILL.md 等 ✓
    )

    # 注意：SkillsMiddleware 是框架自动添加的
    # 当 skills 参数提供时，框架会自动创建 SkillsMiddleware 实例
    # SkillsMiddleware.before_agent 在代理运行前扫描并加载技能描述

    config = {"callbacks": [langfuse_handler]}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 测试：委托给不同子代理
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 测试 1：委托给研究子代理 ---")
    print("研究子代理使用自己的 skills: /skills/research/, /skills/web-search/")
    print("不会继承主代理的 /skills/")

    result = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    """安装vercel-react-best-practices技能。
委托给 researcher 子代理完成，它会使用专门的技能。""",
                )
            ]
        },
        config=config,
    )

    print(f"\n结果:\n{result['messages'][-1].content}")

if __name__ == "__main__":
    example_6()
