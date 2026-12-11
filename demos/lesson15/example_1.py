"""
Lesson 15 - 示例 1：多代理架构概念与实现模式
源文件: lesson15_multi_agent_basics.py (example_1)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
import asyncio
import json
load_dotenv()
langfuse_handler = CallbackHandler()

def example_1():
    """
    示例 1：多代理架构概念与实现模式

    目标：理解多代理系统的基本概念和架构
    知识点：
      - 什么是多代理系统
      - 独立 agent 与子 agent 的区别
      - 何时需要多 agent 架构
    """
    print("\n===== 示例 1：多代理架构概念与实现模式 =====")

    from langchain.agents import create_agent

    from langchain.tools import tool

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 概念说明：独立 Agent vs 子 Agent
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 本课演示的是"独立 Agent"模式：
    #   - 每个 agent 独立创建、独立调用
    #   - agent 之间没有层级关系
    #   - 由外部代码控制执行顺序
    #

    # ===== 定义各领域的专用工具 =====

    # 研究代理的工具
    @tool
    def search_research_papers(topic: str, year: int = 2024) -> str:
        """
        搜索学术研究论文。

        参数:
            topic: 研究主题
            year: 发表年份

        返回:
            相关论文列表
        """
        papers_db = {
            "人工智能": [
                {"title": "大语言模型的最新进展", "authors": "Zhang et al.", "year": 2024},
                {"title": "多模态学习的突破", "authors": "Li et al.", "year": 2024},
                {"title": "强化学习在机器人中的应用", "authors": "Wang et al.", "year": 2023},
            ],
            "机器学习": [
                {"title": "深度学习优化方法", "authors": "Chen et al.", "year": 2024},
                {"title": "自监督学习综述", "authors": "Liu et al.", "year": 2024},
            ],
        }
        papers = papers_db.get(topic, [])
        if not papers:
            return f"未找到关于 '{topic}' 的论文"

        results = []
        for p in papers:
            if p["year"] >= year - 1:  # 返回近两年的论文
                results.append(f"{p['title']} - {p['authors']} ({p['year']})")

        return "\n".join(results) if results else f"暂无 {year} 年后的论文"

    # 写作代理的工具
    @tool
    def generate_outline(topic: str, sections: int = 5) -> str:
        """
        生成文章大纲。

        参数:
            topic: 文章主题
            sections: 章节数量

        返回:
            文章大纲
        """
        outline_templates = {
            "学术论文": [
                "1. 引言（研究背景和意义）",
                "2. 相关工作（文献综述）",
                "3. 方法（核心技术）",
                "4. 实验（结果分析）",
                "5. 结论（总结与展望）",
            ],
            "技术报告": [
                "1. 概述",
                "2. 技术架构",
                "3. 实现细节",
                "4. 性能评估",
                "5. 总结",
            ],
        }

        outline = [f"主题: {topic}", f"类型: 学术论文\n"]
        for section in outline_templates["学术论文"][:sections]:
            outline.append(section)

        return "\n".join(outline)

    # 编辑代理的工具
    @tool
    def review_content(content: str, criteria: str = "学术") -> str:
        """
        审查内容质量。

        参数:
            content: 待审查的内容
            criteria: 审查标准（学术、商业、技术）

        返回:
            审查意见和修改建议
        """
        word_count = len(content)

        review = {
            "word_count": word_count,
            "criteria": criteria,
            "scores": {
                "结构": 85,
                "逻辑性": 80,
                "专业性": 90,
                "可读性": 75,
            },
            "suggestions": [
                "建议增加更多数据支撑论点",
                "部分术语可以进一步解释",
                "结论部分可以更加具体",
            ],
        }

        import json

        return json.dumps(review, ensure_ascii=False, indent=2)

    # ===== 创建各领域专用 Agent =====

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 研究 Agent（独立 agent，负责文献搜索）
    research_agent = create_agent(
        model=model,
        tools=[search_research_papers],
        system_prompt="你是一个研究助手，专门帮助用户查找学术论文。",
    )

    # 写作 Agent（独立 agent，负责内容撰写）
    writing_agent = create_agent(
        model=model,
        tools=[generate_outline],
        system_prompt="你是一个写作专家，帮助用户生成文章大纲和撰写内容。",
    )

    # 编辑 Agent（独立 agent，负责内容审查）
    editing_agent = create_agent(
        model=model,
        tools=[review_content],
        system_prompt="你是一个内容编辑，负责审查和优化文章质量。",
    )

    # ===== 演示多代理架构 =====
    print("\n--- 多代理架构演示 ---")
    print("场景：用户要写一篇关于人工智能的学术论文\n")
    print("说明：此模式为'独立 Agent 顺序执行'，由外部代码控制执行流程\n")

    # 步骤 1：研究 Agent 执行文献调研
    print("[步骤 1] 研究 Agent 执行文献调研")
    # from langgraph.checkpoint.memory import InMemorySaver
    # checkpointer = InMemorySaver()
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：config={"configurable": {"thread_id": "..."}}
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # thread_id 用于标识和追踪一次独立的对话会话。
    #
    # 每个 thread_id 对应一个独立的对话状态（消息历史）。
    # 如果启用了 checkpointer（如 InMemorySaver），系统会根据
    # thread_id 自动保存和恢复对话上下文。
    #
    # 不设置 thread_id：每次调用都是全新的对话，无历史记录。
    # 设置 thread_id：同一 thread_id 的多次调用共享对话历史。
    #
    # 类似微信的"聊天窗口"：
    #   thread_id="research-001" -> 研究对话窗口
    #   thread_id="writing-001" -> 写作对话窗口
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    research_config = {"configurable": {"thread_id": "research-001"}, "callbacks": [langfuse_handler]}
    research_result = research_agent.invoke(
        {"messages": [("user", "帮我搜索人工智能领域的最新论文")]},
        config=research_config,
    )
    print(f"研究结果: {research_result['messages'][-1].content[:200]}...\n")

    # 步骤 2：写作代理生成大纲
    print("[步骤 2] 写作代理生成文章大纲")
    writing_config = {"configurable": {"thread_id": "writing-001"}, "callbacks": [langfuse_handler]}
    writing_result = writing_agent.invoke(
        {"messages": [("user", "帮我生成一篇关于人工智能的学术论文大纲")]},
        config=writing_config,
    )
    print(f"文章大纲: {writing_result['messages'][-1].content}\n")

    # 步骤 3：编辑代理审查内容
    print("[步骤 3] 编辑代理审查内容质量")
    editing_config = {"configurable": {"thread_id": "editing-001"}, "callbacks": [langfuse_handler]}
    editing_result = editing_agent.invoke(
        {"messages": [("user", "帮我审查一下这段学术论文的内容质量")]},
        config=editing_config,
    )
    print(f"审查结果: {editing_result['messages'][-1].content[:200]}...\n")

    print("--- 多代理协作完成 ---")
    print("总结：多代理系统适合复杂任务，每个 agent 专注于特定领域，")
    print("     由外部代码按顺序调用各 agent 完成整体任务。")
    print("\n注意：此示例中各 agent 是独立的，不是子 agent。")

if __name__ == "__main__":
    example_1()
