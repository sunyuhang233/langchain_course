"""
Lesson 18 - 示例 3：渐进式技能加载
源文件: lesson18_multi_agent_tools.py (example_3)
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
    示例 3：渐进式技能加载

    目标：实现技能的渐进式加载与升级
    知识点：
      - 技能等级划分
      - 渐进式激活流程
      - 技能升级机制
    """
    print("\n===== 示例 3：渐进式技能加载 =====")

    # Level 1 技能：基础对话
    @tool
    def greet_user(name: str) -> str:
        """问候用户。"""
        return f"你好，{name}！我是你的全能助手。"

    @tool
    def get_basic_info(topic: str) -> str:
        """获取基本信息。"""
        info = {
            "天气": "今天天气晴朗，温度 25 度",
            "日期": "今天是 2024 年 4 月 7 日",
            "时间": "当前时间是 14:30",
        }
        return info.get(topic, "暂无该信息")

    # Level 2 技能：数据处理
    @tool
    def calculate(expression: str) -> str:
        """执行数学计算。"""
        try:
            result = eval(expression)
            return f"计算结果: {result}"
        except:
            return "计算错误，请检查表达式"

    @tool
    def format_data(data_type: str, data: str) -> str:
        """格式化数据。"""
        if data_type == "json":
            return f"JSON 格式: {{{data}}}"
        elif data_type == "csv":
            return f"CSV 格式: {data.replace(',', '\n')}"
        return data

    # Level 3 技能：高级分析
    @tool
    def statistical_analysis(numbers_str: str) -> str:
        """统计分析。"""
        try:
            numbers = [float(x.strip()) for x in numbers_str.split(",")]
            avg = sum(numbers) / len(numbers)
            max_val = max(numbers)
            min_val = min(numbers)
            return f"平均值: {avg:.2f}, 最大值: {max_val}, 最小值: {min_val}"
        except:
            return "数据格式错误"

    @tool
    def generate_insights(data_summary: str) -> str:
        """生成数据洞察。"""
        return f"基于数据摘要 '{data_summary}' 的洞察：\n- 趋势稳定\n- 建议保持监控"

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # Level 1 代理
    level1_agent = create_agent(
        model=model, tools=[greet_user, get_basic_info], system_prompt="你是 Level 1 助手，可以问候用户和提供基本信息。"
    )

    # Level 2 代理
    level2_agent = create_agent(
        model=model,
        tools=[greet_user, get_basic_info, calculate, format_data],
        system_prompt="""你是 Level 2 助手，拥有 Level 1 全部技能，加上：
- calculate：数学计算
- format_data：数据格式化""",
    )

    # Level 3 代理
    level3_agent = create_agent(
        model=model,
        tools=[greet_user, get_basic_info, calculate, format_data, statistical_analysis, generate_insights],
        system_prompt="""你是 Level 3 全能助手，拥有所有技能：
- Level 1: 基础对话
- Level 2: 数据处理
- Level 3: 统计分析""",
    )

    agents_by_level = {1: level1_agent, 2: level2_agent, 3: level3_agent}

    # 技能等级判断
    def determine_skill_level(question: str) -> int:
        """根据问题复杂度确定所需技能等级。"""
        if any(kw in question for kw in ["统计", "分析", "洞察", "趋势"]):
            return 3
        if any(kw in question for kw in ["计算", "格式化", "转换"]):
            return 2
        return 1

    # 场景 1：Level 1
    print("\n--- 场景 1：Level 1 基础对话 ---")
    q1 = "你好，今天天气怎么样？"
    print(f"用户: {q1}")
    level = determine_skill_level(q1)
    print(f"[技能等级] -> Level {level}")

    result1 = agents_by_level[level].invoke({"messages": [("user", q1)]}, config={"callbacks": [langfuse_handler]})
    print(f"回复: {result1['messages'][-1].content}")

    # 场景 2：Level 2
    print("\n--- 场景 2：Level 2 数据处理 ---")
    q2 = "帮我计算 125 乘以 8"
    print(f"用户: {q2}")
    level = determine_skill_level(q2)
    print(f"[技能等级] -> Level {level}")

    result2 = agents_by_level[level].invoke({"messages": [("user", q2)]}, config={"callbacks": [langfuse_handler]})
    print(f"回复: {result2['messages'][-1].content}")

    # 场景 3：Level 3
    print("\n--- 场景 3：Level 3 统计分析 ---")
    q3 = "请统计这组数据：10, 20, 30, 40, 50 的平均值和最大最小值"
    print(f"用户: {q3}")
    level = determine_skill_level(q3)
    print(f"[技能等级] -> Level {level}")

    result3 = agents_by_level[level].invoke({"messages": [("user", q3)]}, config={"callbacks": [langfuse_handler]})
    print(f"回复: {result3['messages'][-1].content}")

    print("\n--- 渐进式加载总结 ---")
    print("Level 1 -> 基础对话（低资源消耗）")
    print("Level 2 -> + 数据处理（中等资源消耗）")
    print("Level 3 -> + 统计分析（完整资源消耗）")
    print("按问题复杂度动态升级技能等级")

if __name__ == "__main__":
    example_3()
