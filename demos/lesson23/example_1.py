"""
Lesson 23 - 示例 1：StateBackend 加载技能
源文件: lesson23_deepagents_skills.py (example_1)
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

def example_1():
    """
    示例 1：StateBackend 加载技能

    目标：掌握使用 StateBackend 时如何提供技能文件
    知识点：
      - create_file_data() 函数使用
      - invoke 时传入 files 参数
      - 适合场景和限制
    """
    print("\n===== 示例 1：StateBackend 加载技能 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # StateBackend 特点
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # StateBackend 是 Deep Agents 的默认后端。
    #
    # 特点：
    #   - 内存存储，程序重启后数据丢失
    #   - 适合开发、测试、演示
    #   - 技能文件通过 invoke(files={...}) 提供
    #   - 需要使用 create_file_data() 格式化内容
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 创建技能内容
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    python_docs_skill = """---
name: python-docs
description: 用于 Python 相关问题，提供官方文档指导和代码示例
license: MIT
compatibility: 需要网络访问
metadata:
  author: python-team
  version: "1.0"
allowed-tools: fetch_url
---

# python-docs

## Overview
此技能提供 Python 官方文档查询能力。

## Instructions

### 1. 理解问题
分析用户的 Python 问题，确定涉及的概念或模块。

### 2. 获取文档
使用 fetch_url 读取相关文档：
- 官方教程：https://docs.python.org/3/tutorial/
- 库参考：https://docs.python.org/3/library/

### 3. 提供解答
基于文档内容，提供：
1. 直接回答
2. 代码示例
3. 注意事项
4. 参考链接
"""

    sql_query_skill = """---
name: sql-query
description: 用于 SQL 查询编写，提供语法指导和最佳实践
license: MIT
compatibility: 通用
metadata:
  author: db-team
  version: "1.0"
---

# sql-query

## Overview
此技能提供 SQL 查询编写指导。

## Instructions

### 1. 理解需求
明确用户需要查询的数据和目标。

### 2. 编写查询
遵循以下步骤：
1. 确定 SELECT 的列
2. 确定 FROM 的表
3. 添加 WHERE 条件
4. 添加 ORDER BY/GROUP BY（如需要）

### 3. 检查最佳实践
- 使用参数化查询防止 SQL 注入
- 避免 SELECT *
- 添加适当的索引建议

### 4. 提供解释
说明查询的逻辑和预期结果。
"""

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 使用 create_file_data() 格式化
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 重要：StateBackend 不能使用原始字符串
    # 必须使用 create_file_data() 转换为正确格式
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    skills_files = {
        "/skills/python-docs/SKILL.md": create_file_data(python_docs_skill),
        "/skills/sql-query/SKILL.md": create_file_data(sql_query_skill),
    }

    print(f"\n--- 已创建技能文件字典 ---")
    print(f"技能：{skills_files}")

    from deepagents.backends import StateBackend

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 创建 Deep Agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    agent = create_deep_agent(
        model=model,
        skills=["/skills/"],
        system_prompt="""你是编程助手。
你有以下技能：
- python-docs: Python 文档查询
- sql-query: SQL 查询编写

根据用户需求自动使用相应技能。""",
        # backend=StateBackend(),
        # checkpointer=InMemorySaver()
    )

    config = {"callbacks": [langfuse_handler]}

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Invoke 时传入技能文件
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 关键：StateBackend 需要在 invoke 时传入 files 参数
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    print("\n--- 测试：使用 Python 文档技能 ---")

    # 关键：files 必须放在输入字典内，不能作为单独参数
    result = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    """Python 中如何使用列表推导式？
    请使用 python-docs 技能获取准确信息。""",
                )
            ],
            "files": skills_files,  # ← 传入技能文件（放在输入字典内）
        },
        config=config,
    )
    print(f"\n回答:\n{result['messages'][-1].content}")

if __name__ == "__main__":
    example_1()
