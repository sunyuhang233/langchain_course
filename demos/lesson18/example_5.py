"""
Lesson 18 - 示例 5：综合实战 - 全能助手
源文件: lesson18_multi_agent_tools.py (example_5)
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

def example_5():
    """
    示例 5：综合实战 - 全能助手

    目标：构建带技能管理的全能助手
    知识点：
      - 多类别技能管理
      - 技能动态组合
      - 完整业务流程
    """
    print("\n===== 示例 5：综合实战 - 全能助手 =====")

    # 技能分类：数据处理
    @tool
    def sort_data(data_str: str, order: str = "asc") -> str:
        """排序数据。"""
        try:
            data = [float(x.strip()) for x in data_str.split(",")]
            data.sort(reverse=(order == "desc"))
            return f"排序结果 ({order}): {data}"
        except:
            return "数据格式错误"

    @tool
    def filter_data(data_str: str, condition: str) -> str:
        """过滤数据。"""
        try:
            data = [float(x.strip()) for x in data_str.split(",")]
            if condition == ">0":
                filtered = [x for x in data if x > 0]
            elif condition == "<0":
                filtered = [x for x in data if x < 0]
            else:
                filtered = data
            return f"过滤结果 ({condition}): {filtered}"
        except:
            return "数据格式错误"

    # 技能分类：文本处理
    @tool
    def word_count(text: str) -> str:
        """统计词数。"""
        return f"词数: {len(text.split())}, 字符数: {len(text)}"

    @tool
    def reverse_text(text: str) -> str:
        """反转文本。"""
        return text[::-1]

    # 技能分类：知识查询
    @tool
    def query_capital(country: str) -> str:
        """查询国家首都。"""
        capitals = {
            "中国": "北京",
            "美国": "华盛顿",
            "日本": "东京",
            "英国": "伦敦",
            "法国": "巴黎",
        }
        return capitals.get(country, "暂无该国家信息")

    @tool
    def query_formula(subject: str) -> str:
        """查询公式。"""
        formulas = {
            "勾股定理": "a^2 + b^2 = c^2",
            "圆面积": "π * r^2",
            "圆周长": "2 * π * r",
            "三角面积": "底 * 高 / 2",
        }
        return formulas.get(subject, "暂无该公式")

    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 全能代理（所有技能）
    omnibus_agent = create_agent(
        model=model,
        tools=[sort_data, filter_data, word_count, reverse_text, query_capital, query_formula],
        system_prompt="""你是全能助手，拥有以下所有技能：
- 数据处理：排序、过滤数据
- 文本处理：词数统计、文本反转
- 知识查询：国家首都、数学公式

请根据用户需求自动选择合适的技能类别完成任务。""",
    )

    # 场景 1：数据处理
    print("\n--- 场景 1：数据处理 ---")
    print("用户: 请把这组数据降序排列：3, 1, 4, 1, 5, 9, 2, 6")
    result1 = omnibus_agent.invoke(
        {"messages": [("user", "请将数据 3, 1, 4, 1, 5, 9, 2, 6 按降序排列")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result1['messages'][-1].content}")

    # 场景 2：文本处理
    print("\n--- 场景 2：文本处理 ---")
    print("用户: 请统计这句话的词数：Hello World This Is A Test")
    result2 = omnibus_agent.invoke(
        {"messages": [("user", "统计词数：Hello World This Is A Test")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result2['messages'][-1].content}")

    # 场景 3：知识查询
    print("\n--- 场景 3：知识查询 ---")
    print("用户: 日本的首都是哪里？圆的面积公式是什么？")
    result3 = omnibus_agent.invoke(
        {"messages": [("user", "查询日本的首都，以及圆的面积公式")]}, config={"callbacks": [langfuse_handler]}
    )
    print(f"回复: {result3['messages'][-1].content}")

    # 场景 4：多技能协作
    print("\n--- 场景 4：多技能协作 ---")
    print("用户: 先过滤出正数，再排序")
    result4 = omnibus_agent.invoke(
        {"messages": [("user", "对于数据 -5, 3, -1, 8, -2, 6，请先过滤出正数，再降序排列")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"回复: {result4['messages'][-1].content}")

    print("\n--- 全能助手总结 ---")
    print("1. 多类别技能：数据处理、文本处理、知识查询")
    print("2. 自动路由：根据问题类型自动选择技能")
    print("3. 技能组合：多个技能可以协作完成复杂任务")
    print("4. 可扩展：新增技能只需注册到对应类别")

if __name__ == "__main__":
    example_5()
