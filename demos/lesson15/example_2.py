"""
Lesson 15 - 示例 2：个人助理案例 - 多专家协作
源文件: lesson15_multi_agent_basics.py (example_2)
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

def example_2():
    """
    示例 2：个人助理案例 - 多专家协作

    目标：构建一个由多个专家代理组成的个人助理系统
    知识点：
      - 多专家代理设计
      - 任务路由分发
      - 结果聚合与呈现
    """
    print("\n===== 示例 2：个人助理案例 - 多专家协作 =====")

    from langchain.agents import create_agent
    from langchain.tools import tool

    # ===== 专家代理工具定义 =====

    # 健康顾问工具
    @tool
    def get_health_advice(concern: str) -> str:
        """
        获取健康建议。

        参数:
            concern: 健康关注点（如睡眠、饮食、运动）

        返回:
            专业健康建议
        """
        advice_db = {
            "睡眠": "建议：1) 保持规律作息；2) 睡前避免使用电子设备；3) 创建舒适的睡眠环境；4) 适量运动但避免睡前剧烈运动。",
            "饮食": "建议：1) 均衡膳食，多蔬果少油脂；2) 每日饮水 2000ml；3) 减少加工食品摄入；4) 规律三餐。",
            "运动": "建议：1) 每周至少 150 分钟中等强度有氧运动；2) 结合力量训练；3) 运动前后做好热身和拉伸。",
        }
        return advice_db.get(concern, f"建议咨询专业医生获取关于 '{concern}' 的详细指导。")

    # 财务顾问工具
    @tool
    def get_financial_advice(goal: str) -> str:
        """
        获取理财建议。

        参数:
            goal: 理财目标（如储蓄、投资、消费）

        返回:
            专业理财建议
        """
        advice_db = {
            "储蓄": "建议：1) 制定月度预算；2) 自动转账储蓄（收入的 20%）；3) 建立应急基金（3-6 个月生活费）。",
            "投资": "建议：1) 分散投资降低风险；2) 长期投资优于短期投机；3) 了解自身风险承受能力。",
            "消费": "建议：1) 区分需要和想要；2) 大额消费前等待 48 小时；3) 使用记账软件跟踪支出。",
        }
        return advice_db.get(goal, f"建议咨询持牌理财顾问获取关于 '{goal}' 的详细指导。")

    # 学习顾问工具
    @tool
    def get_learning_plan(subject: str, hours_per_week: int = 10) -> str:
        """
        生成学习计划。

        参数:
            subject: 学习科目
            hours_per_week: 每周学习小时数

        返回:
            详细学习计划
        """
        plans_db = {
            "编程": {
                "周计划": f"每周 {hours_per_week} 小时",
                "阶段 1": "基础语法（2 周）",
                "阶段 2": "项目实战（4 周）",
                "阶段 3": "算法与数据结构（4 周）",
                "推荐资源": "在线课程、开源项目、编程社区",
            },
            "英语": {
                "周计划": f"每周 {hours_per_week} 小时",
                "阶段 1": "词汇与语法（4 周）",
                "阶段 2": "听力与口语（4 周）",
                "阶段 3": "阅读与写作（4 周）",
                "推荐资源": "英语学习 App、英文播客、外教练习",
            },
        }
        plan = plans_db.get(subject)
        if plan:
            return json.dumps(plan, ensure_ascii=False, indent=2)
        return f"暂无 '{subject}' 的标准学习计划，建议咨询专业导师。"

    # ===== 创建专家代理 =====
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 使用 InMemorySaver 实现多轮对话记忆
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # checkpointer 用于保存对话状态，使代理能够记住之前的交互。
    # 同一 thread_id 的多次调用共享对话历史。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    from langgraph.checkpoint.memory import InMemorySaver

    # 健康顾问代理（带记忆）
    health_agent = create_agent(
        model=model,
        tools=[get_health_advice],
        system_prompt="你是一个健康顾问，专注于为用户提供科学的健康建议。记住用户的健康偏好和历史咨询记录。",
        checkpointer=InMemorySaver(),
    )

    # 财务顾问代理（带记忆）
    finance_agent = create_agent(
        model=model,
        tools=[get_financial_advice],
        system_prompt="你是一个理财顾问，帮助用户制定合理的财务规划。记住用户的财务目标和风险偏好。",
        checkpointer=InMemorySaver(),
    )

    # 学习顾问代理（带记忆）
    learning_agent = create_agent(
        model=model,
        tools=[get_learning_plan],
        system_prompt="你是一个学习规划师，帮助用户制定高效的学习计划。记住用户的学习进度和偏好。",
        checkpointer=InMemorySaver(),
    )

    # ===== 演示个人助理系统 =====
    print("\n--- 个人助理系统演示 ---")
    print("场景：用户向个人助理提出不同领域的问题，并展示多轮对话记忆能力\n")

    # 场景 1：健康咨询
    print("[场景 1] 健康咨询")
    health_config = {"configurable": {"thread_id": "health-001"}, "callbacks": [langfuse_handler]}
    health_result = health_agent.invoke(
        {"messages": [("user", "我最近睡眠质量不好，有什么建议？")]},
        config=health_config,
    )
    print(f"健康顾问：{health_result['messages'][-1].content}\n")

    # 场景 2：理财规划
    print("[场景 2] 理财规划")
    finance_config = {"configurable": {"thread_id": "finance-001"}, "callbacks": [langfuse_handler]}
    finance_result = finance_agent.invoke(
        {"messages": [("user", "我想开始学习投资理财，有什么建议？")]},
        config=finance_config,
    )
    print(f"理财顾问：{finance_result['messages'][-1].content}\n")

    # 场景 3：学习规划
    print("[场景 3] 学习规划")
    learning_config = {"configurable": {"thread_id": "learning-001"}, "callbacks": [langfuse_handler]}
    learning_result = learning_agent.invoke(
        {"messages": [("user", "我想学编程，每周能有 10 小时，帮我做个计划")]},
        config=learning_config,
    )
    print(f"学习顾问：{learning_result['messages'][-1].content}\n")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 多轮对话演示：展示记忆能力
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 多轮对话演示：健康顾问记住之前的咨询 ---")
    print("说明：使用相同的 thread_id='health-001'，代理能记住之前的对话内容\n")

    # 第一轮：用户咨询睡眠问题（已在上面执行）
    print("[第一轮] 用户：我最近睡眠质量不好，有什么建议？")
    print("  （已在场景 1 中回答）\n")

    # 第二轮：用户追问，代理需要记住之前的上下文
    print("[第二轮] 用户：刚才你说的睡前避免使用电子设备，那如果必须用手机工作怎么办？")
    health_result_round2 = health_agent.invoke(
        {"messages": [("user", "刚才你说的睡前避免使用电子设备，那如果必须用手机工作怎么办？")]},
        config=health_config,  # 使用相同的 thread_id
    )
    print(f"健康顾问：{health_result_round2['messages'][-1].content}\n")

    # 第三轮：用户再次追问，展示持续记忆
    print("[第三轮] 用户：还有我之前说的睡眠不好，你觉得需要去医院检查吗？")
    health_result_round3 = health_agent.invoke(
        {"messages": [("user", "还有我之前说的睡眠不好，你觉得需要去医院检查吗？")]},
        config=health_config,  # 使用相同的 thread_id
    )
    print(f"健康顾问：{health_result_round3['messages'][-1].content}\n")

    print("--- 个人助理系统演示完成 ---")
    print("总结：通过 checkpointer + thread_id，代理能够记住多轮对话历史，")
    print("     实现更自然的交互体验。")

if __name__ == "__main__":
    example_2()
