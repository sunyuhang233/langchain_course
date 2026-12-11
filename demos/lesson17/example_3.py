"""
Lesson 17 - 示例 3：动态路由决策
源文件: lesson17_multi_agent_router.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    """
    示例 3：动态路由决策

    目标：基于多种因素动态决定路由策略
    知识点：
      - 多维度评估（紧急度、复杂度、权限）
      - 路由权重计算
      - 动态策略调整
    """
    print("\n===== 示例 3：动态路由决策 =====")

    # 评估工具
    @tool
    def assess_urgency(question: str) -> str:
        """评估问题紧急度。"""
        urgent_keywords = ["紧急", "立刻", "马上", "崩溃", "无法使用", "宕机"]
        for kw in urgent_keywords:
            if kw in question:
                return "HIGH"
        return "NORMAL"

    @tool
    def assess_complexity(question: str) -> str:
        """评估问题复杂度。"""
        if len(question) > 50 or any(kw in question for kw in ["如何", "为什么", "分析"]):
            return "COMPLEX"
        return "SIMPLE"

    @tool
    def check_user_level(user_id: str) -> str:
        """查询用户等级。"""
        levels = {"U001": "VIP", "U002": "PRO", "U003": "FREE"}
        return levels.get(user_id, "FREE")

    # 快速响应工具
    @tool
    def quick_response(question: str) -> str:
        """快速响应简单问题。"""
        faqs = {
            "密码": "请点击登录页的'忘记密码'链接重置",
            "登录": "请使用邮箱和密码登录，或绑定手机号",
            "注册": "请访问注册页面，填写邮箱和密码",
        }
        for kw, ans in faqs.items():
            if kw in question:
                return ans
        return "请稍等，正在为您转接专员"

    # 专家处理工具
    @tool
    def expert_analysis(issue: str) -> str:
        """专家分析复杂问题。"""
        return f"专家分析：{issue[:50]}...\n建议：需要进一步排查，预计 2 小时内回复"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 评估代理
    evaluator_agent = create_agent(
        model=model,
        tools=[assess_urgency, assess_complexity, check_user_level],
        system_prompt="""你是问题评估器，请分析以下问题并输出评估结果：
格式：URGENCY:HIGH/NORMAL, COMPLEXITY:SIMPLE/COMPLEX, LEVEL:VIP/PRO/FREE""",
    )

    # 快速响应代理
    fast_agent = create_agent(
        model=model, tools=[quick_response], system_prompt="你是快速响应助手，请直接回答简单问题。"
    )

    # 专家代理
    expert_agent = create_agent(
        model=model, tools=[expert_analysis], system_prompt="你是技术专家，请分析复杂问题并给出专业建议。"
    )

    # VIP 专属代理
    vip_agent = create_agent(
        model=model, tools=[expert_analysis], system_prompt="你是 VIP 专属顾问，请为 VIP 用户提供最高优先级服务。"
    )

    # 动态路由逻辑
    def dynamic_route(urgency: str, complexity: str, level: str) -> str:
        """根据评估结果动态路由。"""
        if level == "VIP":
            return "vip"
        if urgency == "HIGH" and complexity == "SIMPLE":
            return "fast"
        if complexity == "COMPLEX":
            return "expert"
        return "fast"

    # 代理映射
    agent_map = {
        "fast": fast_agent,
        "expert": expert_agent,
        "vip": vip_agent,
    }

    def execute_dynamic_route(question: str, user_id: str):
        """执行完整的动态路由流程"""
        # 1. 评估问题
        eval_result = evaluator_agent.invoke(
            {"messages": [("user", f"评估问题：{question}，用户 ID：{user_id}")]},
            config={"callbacks": [langfuse_handler]},
        )
        eval_text = eval_result["messages"][-1].content
        print(f"评估结果：{eval_text}")

        # 2. 解析评估结果
        urgency = "NORMAL"
        complexity = "SIMPLE"
        level = "FREE"
        for part in eval_text.split(","):
            part = part.strip()
            if "URGENCY:" in part:
                urgency = part.split(":")[1].strip()
            elif "COMPLEXITY:" in part:
                complexity = part.split(":")[1].strip()
            elif "LEVEL:" in part:
                level = part.split(":")[1].strip()

        # 3. 使用 dynamic_route 动态路由决策
        route = dynamic_route(urgency, complexity, level)
        print(f"[动态路由决策] -> {route} (紧急度:{urgency}, 复杂度:{complexity}, 用户等级:{level})")

        # 4. 调用对应代理
        agent = agent_map.get(route, fast_agent)
        result = agent.invoke(
            {"messages": [("user", f"{'VIP 用户咨询：' if route == 'vip' else ''}{question}")]},
            config={"callbacks": [langfuse_handler]},
        )
        return result["messages"][-1].content

    # 测试场景
    print("\n--- 场景 1：普通用户的简单问题 ---")
    question1 = "忘记密码怎么办？"
    user_id1 = "U003"
    print(f"用户 ({user_id1}): {question1}")
    response1 = execute_dynamic_route(question1, user_id1)
    print(f"回复：{response1}")

    print("\n--- 场景 2：VIP 用户的复杂问题 ---")
    question2 = "系统架构的扩展性如何？能支持多少并发？"
    user_id2 = "U001"
    print(f"用户 ({user_id2}): {question2}")
    response2 = execute_dynamic_route(question2, user_id2)
    print(f"回复：{response2}")

    print("\n--- 动态路由决策树 ---")
    print("问题 -> 评估 (紧急度/复杂度/用户等级) -> dynamic_route() -> 选择代理")
    print("VIP 用户 -> VIP 代理（最高优先级）")
    print("高紧急 + 低复杂度 -> 快速响应代理")
    print("高复杂度 -> 专家代理")
    print("其他 -> 快速响应代理")

if __name__ == "__main__":
    example_3()
