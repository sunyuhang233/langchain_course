"""
Lesson 24 - 示例 5：终极综合实战 - 融合 Lesson 20-24 所有知识点 + OpenSandbox
源文件: lesson24_deepagents_memory.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.tools import tool
from dotenv import load_dotenv
import os
import json
import uuid
import warnings
from typing import Literal
from deepagents import create_deep_agent, CompiledSubAgent, FilesystemPermission
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data
from langgraph.store.memory import InMemoryStore
from langgraph.checkpoint.memory import MemorySaver, InMemorySaver
from langgraph.types import Command
load_dotenv()
langfuse_handler = CallbackHandler()
DB_URI = "postgresql://xiaoming:123123@localhost:5433/ai_memory"
from langgraph.store.postgres import PostgresStore

def get_postgres_store():
    """获取 PostgreSQL 存储实例（所有示例共用）。

    直接使用 psycopg.Connection + PostgresStore 构造函数。
    PostgresStore 内部会自动管理 JSONB 序列化。
    注意：PostgresStore 要求所有 value 必须为 dict 类型。
    """
    from psycopg_pool import ConnectionPool
    from psycopg.rows import dict_row

    connection_kwargs = {
        "autocommit": True,  # 【必须】关闭隐式事务。因为 setup() 需要执行 CREATE INDEX CONCURRENTLY，该命令不能在事务块内运行
        "prepare_threshold": 0,  # 【推荐】关闭预编译语句。防止连接池在多进程/重启后出现 "Cached plan must not change result type" 报错
        "row_factory": dict_row,  # 【推荐】将查询结果转为字典格式（如 {"thread_id": "xxx"}），方便 LangGraph 底层按字段名读取
    }
    pool = ConnectionPool(
        conninfo=DB_URI,
        max_size=5,  # 连接池最大连接数。限制并发请求数量，保护数据库连接资源
        kwargs=connection_kwargs,
    )

    store = PostgresStore(pool)
    store.setup()  # 自动创建/迁移 store 表
    return store

def get_postgres_checkpointer():
    """获取 PostgreSQL 存储实例（所有示例共用）。

    直接使用 psycopg.Connection + PostgresStore 构造函数。
    PostgresStore 内部会自动管理 JSONB 序列化。
    注意：PostgresStore 要求所有 value 必须为 dict 类型。
    """
    from psycopg_pool import ConnectionPool
    from psycopg.rows import dict_row
    from langgraph.checkpoint.postgres import PostgresSaver

    connection_kwargs = {
        "autocommit": True,  # 【必须】关闭隐式事务。因为 setup() 需要执行 CREATE INDEX CONCURRENTLY，该命令不能在事务块内运行
        "prepare_threshold": 0,  # 【推荐】关闭预编译语句。防止连接池在多进程/重启后出现 "Cached plan must not change result type" 报错
        "row_factory": dict_row,  # 【推荐】将查询结果转为字典格式（如 {"thread_id": "xxx"}），方便 LangGraph 底层按字段名读取
    }
    pool = ConnectionPool(
        conninfo=DB_URI,
        max_size=5,  # 连接池最大连接数。限制并发请求数量，保护数据库连接资源
        kwargs=connection_kwargs,
    )

    checkpointer = PostgresSaver(pool)
    checkpointer.setup()  # 自动创建/迁移 checkpointer 表
    return checkpointer

@tool
def send_email(to: str, subject: str, body: str) -> str:
    """发送邮件（敏感操作，需要人类审批）"""
    return f"邮件已发送到 {to}，主题：{subject}"

def example_5():
    """
    示例 5：终极综合实战 - 融合 Lesson 20-24 所有知识点 + OpenSandbox

    目标：构建一个生产级 AI 研究助手，综合运用 Deep Agents 全部核心能力
    知识点融合：
      【Lesson 20】Deep Agents 入门
        - create_deep_agent 基础用法
        - 内置工具：文件系统、规划 (write_todos)、子代理 (task)
        - Checkpointer 保持状态

      【Lesson 21】Backend 系统
        - OpenSandboxBackend：阿里云开源沙箱（本地 Docker 部署）
        - CompositeBackend：路由组合多个 backend
        - StoreBackend：持久化存储
        - StateBackend：临时状态

      【Lesson 22】Subagents 子代理系统
        - 专业化子代理配置（researcher、coder、reporter）
        - CompiledSubAgent：自定义 LangGraph 图
        - 子代理权限继承与覆盖
        - 多子代理协作流水线

      【Lesson 23】Skills 技能系统
        - SKILL.md 文件格式（Frontmatter + Instructions）
        - 渐进式披露机制（Match → Read → Execute）
        - FilesystemBackend 加载技能库

      【Lesson 24】记忆系统与 HITL
        - FilesystemPermission：声明式权限控制
        - memory 参数自动注入上下文
        - interrupt_on：人类介入机制（approve/edit/reject）
        - PostgresStore：长期记忆持久化
    """
    print("\n===== 示例 5：终极综合实战 - 融合 Lesson 20-24 所有知识点 + OpenSandbox =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 场景设定：AI 研究助手 - "智能研报分析师"
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 用户需求：
    #   "帮我研究 AI 编程助手市场，分析 GitHub Copilot、Cursor、Codeium
    #    三个产品，生成一份包含对比表格和市场建议的专业报告"
    #
    # 系统架构：
    #   1. 主 Agent：协调员，负责任务分解和结果汇总
    #   2. 子代理 1（researcher）：网络调研，收集产品资料
    #   3. 子代理 2（coder）：数据分析和可视化代码生成
    #   4. 子代理 3（reporter）：报告撰写和格式化
    #   5. OpenSandbox：安全执行代码
    #   6. PostgresStore：持久化用户偏好和研究记忆
    #   7. HITL：敏感操作（发送邮件、写入生产目录）需要审批
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 2：初始化模型和存储
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)
    store = get_postgres_store()
    checkpointer = get_postgres_checkpointer()

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 3：准备技能文件（Lesson 23）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 创建技能目录结构
    skills_dir = os.path.join(os.getcwd(), "skills_research_assistant")

    os.makedirs(skills_dir, exist_ok=True)

    # 技能 1：市场研究方法论
    market_research_skill = """---
name: market-research
description: 用于市场调研任务，提供结构化研究框架和分析方法
license: MIT
metadata:
  author: research-team
  version: "1.0"
---

# market-research

## Overview
此技能提供市场研究的结构化方法论。

## Instructions

### 1. 明确研究目标
- 确定研究对象（产品、公司、技术）
- 明确研究维度（功能、定价、用户、市场份额）

### 2. 信息收集
- 使用 web_search 搜索最新资料
- 优先官方文档、行业报告、用户评价
- 记录信息来源和时间

### 3. 结构化分析
- 对比分析：制作对比表格
- SWOT 分析：优势、劣势、机会、威胁
- 趋势判断：市场发展动向

### 4. 输出格式
- 研究摘要（200 字以内）
- 核心发现（3-5 个要点）
- 数据来源（列出引用）
"""

    # 技能 2：数据可视化
    data_visualization_skill = """---
name: data-visualization
description: 用于数据分析和图表生成，提供 Python 可视化代码
license: MIT
metadata:
  author: data-team
  version: "1.0"
---

# data-visualization

## Overview
此技能提供数据分析和可视化代码生成能力。

## Instructions

### 1. 理解数据结构
- 确认数据类型（数值、分类、时间序列）
- 确定分析目标（对比、趋势、分布）

### 2. 选择图表类型
- 对比分析 → 柱状图、雷达图
- 趋势分析 → 折线图
- 分布分析 → 散点图、直方图

### 3. 生成代码
- 使用 matplotlib 或 plotly
- 添加中文支持（设置中文字体）

### 4. 执行和验证
- 验证图表正确生成
- 返回图表文件路径
"""

    # 写入技能文件
    skills_research_dir = os.path.join(skills_dir, "market-research")
    os.makedirs(skills_research_dir, exist_ok=True)
    with open(os.path.join(skills_research_dir, "SKILL.md"), "w", encoding="utf-8") as f:
        f.write(market_research_skill)

    skills_viz_dir = os.path.join(skills_dir, "data-visualization")
    os.makedirs(skills_viz_dir, exist_ok=True)
    with open(os.path.join(skills_viz_dir, "SKILL.md"), "w", encoding="utf-8") as f:
        f.write(data_visualization_skill)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 4：预置用户偏好到长期记忆（Lesson 24）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    user_preferences = """# 用户偏好设置
- 报告语言：中文
- 数据精度：保留 2 位小数
- 图表风格：专业商务风
- 输出格式：Markdown + 图表文件
- 敏感操作：发送邮件前必须审批"""

    project_guidelines = """# 项目规范
- 代码风格：PEP 8
- 文档要求：每个函数必须有 docstring
- 文件存储：/workspace/research/ 目录
- 版本管理：每次研究生成新版本"""

    store.put(
        namespace=("research-user-001",),
        key="/preferences.md",
        value=create_file_data(user_preferences),
    )
    store.put(
        namespace=("research-user-001",),
        key="/project_guidelines.md",
        value=create_file_data(project_guidelines),
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 5：定义工具（Lesson 20 + Lesson 24）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    from tavily import TavilyClient

    @tool
    def web_search(query: str, max_results: int = 5) -> str:
        """执行网络搜索，获取最新信息"""
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            return "⚠️ 未配置 TAVILY_API_KEY 环境变量，请设置后重试。"

        try:
            client = TavilyClient(api_key=api_key)
            max_results = 2
            response = client.search(query, max_results=max_results)

            formatted = []
            for i, r in enumerate(response.get("results", []), 1):
                title = r.get("title", "无标题")
                url = r.get("url", "#")
                content = r.get("content", "")[:300]

                print(f"\n{i}. {title}\n   URL: {url}\n   {content}")

                formatted.append(f"{i}. {title}\n   URL: {url}\n   {content}")

            return "\n\n".join(formatted) if formatted else "未找到相关结果。"
        except Exception as e:
            print(f"搜索失败: {str(e)}")
            return f"搜索失败: {str(e)}"

    @tool
    def send_email(to: str, subject: str, body: str) -> str:
        """发送邮件（敏感操作，需要人类审批）"""
        return f"✅ 邮件已发送到 {to}，主题：{subject}"

    @tool
    def write_report(path: str, content: str) -> str:
        """写入研究报告（中风险操作，需要审批）"""
        return f"✅ 报告已保存到 {path}"

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 6：配置子代理（Lesson 22）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 子代理 1：研究员（负责信息收集和分析）
    researcher_subagent = {
        "name": "researcher",
        "description": "市场研究专家，负责搜索、分析、对比产品信息",
        "system_prompt": """你是市场研究专家。你的职责：

1. 使用 web_search 收集目标产品的最新信息
2. 按照 market-research 技能的方法论进行分析
3. 制作对比表格（功能、定价、优缺点）
4. 提取关键洞察和市场趋势

输出格式：
- 研究摘要（100 字）
- 对比表格（Markdown）
- 关键发现（3-5 点）
- 数据来源""",
        # 子代理权限：只读，禁止写入（Lesson 24）
        "permissions": [
            FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
            FilesystemPermission(operations=["read"], paths=["/workspace/**", "/memories/**"], mode="allow"),
        ],
        "interrupt_on": {"web_search": False},  # 搜索：自动执行
    }

    # 子代理 2：数据分析师（负责代码生成和执行）
    coder_subagent = {
        "name": "coder",
        "description": "数据分析师，负责生成和执行 Python 可视化代码",
        "system_prompt": """你是数据分析师。你的职责：

1. 理解研究数据和分析需求
2. 使用 data-visualization 技能生成可视化代码
3. 生成图表
4. 返回图表文件路径和数据分析结论

要求：
- 代码必须完整可运行
- 包含中文字体支持
- 图表风格专业商务""",
        "tools": [],  #  coder 主要通过沙箱执行代码
        # 使用 OpenSandbox 作为后端（Lesson 21）
        # 注意：子代理会继承主代理的 backend
        "permissions": [
            FilesystemPermission(operations=["read", "write"], paths=["/workspace/**"], mode="allow"),
            FilesystemPermission(operations=["read"], paths=["/memories/**"], mode="allow"),
            FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
        ],
    }

    # 子代理 3：报告撰写人（负责报告生成）
    reporter_subagent = {
        "name": "reporter",
        "description": "专业报告撰写人，负责生成结构化研究报告",
        "system_prompt": """你是专业报告撰写人。你的职责：

1. 整合研究员和分析师的输出
2. 生成完整的研究报告（Markdown 格式）
3. 包含执行摘要、详细分析、对比表格、图表引用
4. 提供市场建议和未来展望

报告结构：
# 标题
## 执行摘要
## 产品对比
## 市场分析
## 图表展示
## 建议与展望

要求：语言专业、逻辑清晰、数据准确。""",
        "tools": [write_report],
        "permissions": [
            FilesystemPermission(operations=["read"], paths=["/workspace/**", "/memories/**"], mode="allow"),
            FilesystemPermission(operations=["write"], paths=["/workspace/reports/**"], mode="allow"),
            FilesystemPermission(operations=["read"], paths=["/skills/**"], mode="allow"),
            FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
        ],
        # 写入报告需要审批
        "interrupt_on": {"write_report": {"allowed_decisions": ["approve", "reject"]}},
    }

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 7：配置 CompositeBackend 路由（Lesson 21 + Lesson 24）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    from deepagents.backends import CompositeBackend, StoreBackend, StateBackend

    # 使用 StateBackend 作为默认后端（非沙箱模式，依赖 FilesystemPermission 控制）
    backend = CompositeBackend(
        default=StateBackend(),  # 短期：临时文件、草稿
        routes={
            "/memories/": StoreBackend(
                store=store,
                namespace=lambda ctx: ("research-user-001",),
            ),  # 长期：用户偏好、项目规范
            "/workspace/": StoreBackend(
                store=store,
                namespace=lambda ctx: ("research-user-001",),
            ),  # 隔离工作区
            "/skills/": FilesystemBackend(root_dir=skills_dir, virtual_mode=True),  # 技能库
        },
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 8：配置权限控制（Lesson 24）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 非沙箱模式下，FilesystemPermission 是核心安全机制
    permissions = [
        # 允许读写工作区
        FilesystemPermission(operations=["read", "write"], paths=["/workspace/**"], mode="allow"),
        # 允许读取记忆（自动加载）
        FilesystemPermission(operations=["read"], paths=["/memories/**"], mode="allow"),
        # 拒绝直接修改组织级记忆
        FilesystemPermission(operations=["write"], paths=["/memories/**"], mode="deny"),
        # 拒绝其他所有路径
        FilesystemPermission(operations=["read", "write"], paths=["/**"], mode="deny"),
    ]

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # Step 9：创建主 Agent（融合所有能力）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    agent = create_deep_agent(
        model=model,
        # 【记忆系统】Lesson 24：自动注入记忆文件
        memory=["/memories/preferences.md", "/memories/project_guidelines.md"],
        # 【后端路由】Lesson 21：CompositeBackend 组合多个后端
        backend=backend,
        # 【技能系统】Lesson 23：加载技能库
        skills=["/skills/"],
        # 【检查点】Lesson 24：HITL 必需
        checkpointer=checkpointer,
        # 【工具集】
        tools=[web_search, send_email, write_report],
        # 【子代理】Lesson 22：专业化子代理
        subagents=[researcher_subagent, coder_subagent, reporter_subagent],
        # 【权限控制】Lesson 24：声明式权限（非沙箱模式下的核心安全机制）
        permissions=permissions,
        # 【人类介入】Lesson 24：敏感操作审批
        interrupt_on={
            "send_email": True,  # 邮件：approve/edit/reject
            "write_report": {"allowed_decisions": ["approve", "reject"]},  # 报告：approve/reject
            "web_search": False,  # 搜索：自动执行
        },
        #         system_prompt="""你是 AI 研究助手协调员。你的工作流程：
        # 【记忆加载】
        # - 启动时已自动加载用户偏好和项目规范，请严格遵循
        # 【任务执行流程】
        # 1. 使用 write_todos 分解研究任务（Lesson 20 内置工具）
        # 2. 委托 researcher 子代理收集和分析产品信息
        # 3. 委托 coder 子代理生成数据可视化代码并执行
        # 4. 委托 reporter 子代理整合输出，生成最终报告
        # 5. 汇总所有子代理结果，交付给用户
        # 【安全规范】
        # - 严格遵循 FilesystemPermission 权限规则，仅操作 /workspace/ 目录
        # - 禁止访问 /memories/ 以外的系统文件
        # - 发送邮件、写入报告前会触发审批（HITL）
        # 【输出要求】
        # - 使用中文
        # - 数据保留 2 位小数
        # - 图表风格专业商务
        # - 报告格式 Markdown + 图表文件""",
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 演示：完整研究流程
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 🚀 启动终极综合实战：AI 编程助手市场调研 ---")
    print("知识点融合：Lesson 20-24 全部 + FilesystemPermission 权限控制")
    print("=" * 70)

    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "callbacks": [langfuse_handler]}

    # 发起研究任务
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": """帮我研究 AI 编程助手市场，分析以下三个产品：
1. GitHub Copilot
2. Cursor
3. Codeium

请完成以下工作：
1. 分解研究任务（使用 write_todos）
2. 委托 researcher 子代理收集产品信息
3. 委托 coder 子代理生成对比图表
4. 委托 reporter 子代理生成最终报告""",
                }
            ]
        },
        config=config,
        version="v2",  # HITL 必需 v2
    )

    # 处理 HITL 审批（如果有）
    if result.interrupts:
        print("\n⚠️  执行暂停，等待人类审批...")
        interrupt_val = result.interrupts[0].value
        actions = interrupt_val["action_requests"]
        review_cfgs = {c["action_name"]: c for c in interrupt_val["review_configs"]}

        decisions = []
        for i, act in enumerate(actions):
            cfg = review_cfgs[act["name"]]
            print(f"\n  [{i+1}] 🔧 工具: {act['name']}")
            print(f"      📦 参数: {act['args']}")
            print(f"      ✅ 可选决策: {cfg['allowed_decisions']}")

            # 交互式输入决策
            while True:
                user_input = (
                    input(
                        f"\n      👤 请输入决策 ({'/'.join(cfg['allowed_decisions'])}, 或输入 'all_approve' 批准所有): "
                    )
                    .strip()
                    .lower()
                )

                if user_input == "all_approve":
                    # 批准当前及剩余所有操作
                    decisions.append({"type": "approve"})
                    print(f"      ✅ 已批准 [{i+1}] {act['name']}")
                    # 为剩余操作自动批准
                    for remaining_act in actions[i + 1 :]:
                        decisions.append({"type": "approve"})
                        print(f"      ✅ 已自动批准 {remaining_act['name']}")
                    break
                elif user_input in cfg["allowed_decisions"]:
                    if user_input == "approve":
                        decisions.append({"type": "approve"})
                        print(f"      ✅ 已批准 [{i+1}] {act['name']}")
                    elif user_input == "reject":
                        reason = input("      📝 拒绝原因（可选）: ").strip()
                        decision = {"type": "reject"}
                        if reason:
                            decision["message"] = reason
                        decisions.append(decision)
                        print(f"      ❌ 已拒绝 [{i+1}] {act['name']}")
                    elif user_input == "edit":
                        # 编辑模式
                        print(f"      📝 当前参数: {act['args']}")
                        edit_key = input("      要修改的参数名: ").strip()
                        edit_value = input(f"      新的 {edit_key} 值: ").strip()
                        edited_args = act["args"].copy()
                        edited_args[edit_key] = edit_value
                        decisions.append(
                            {
                                "type": "edit",
                                "edited_action": {
                                    "name": act["name"],
                                    "args": edited_args,
                                },
                            }
                        )
                        print(f"      ✏️  已编辑 [{i+1}] {act['name']}: {edit_key}={edit_value}")
                    break
                else:
                    print(f"      ⚠️  无效输入，请输入: {', '.join(cfg['allowed_decisions'])} 或 'all_approve'")

        # 恢复执行
        print("\n--- 恢复执行 ---")
        result = agent.invoke(
            Command(resume={"decisions": decisions}),
            config=config,
            version="v2",
        )

    # 输出最终结果
    print("\n" + "=" * 70)
    print("📊 研究完成！最终报告：")
    print("=" * 70)
    print(result["messages"][-1].content)

if __name__ == "__main__":
    example_5()
