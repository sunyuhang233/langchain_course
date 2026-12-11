"""
Lesson 02 - 示例 5：综合实战 - 智能数据分析助手
源文件: lesson02_models_and_messages.py (example_5)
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
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_5():
    """
    示例 5：综合实战 - 智能数据分析助手

    目标：综合运用所有知识，创建生产级 Agent
    知识点：
      - 模型参数配置
      - 多工具协作
      - 结构化输出
      - 流式输出
      - 完整的实战项目
    """
    print("\n===== 示例 5：综合实战 - 智能数据分析助手 =====")

    # 工具 1：计算器
    @tool
    def calculator(expression: str) -> str:
        """
        计算数学表达式。

        参数:
            expression: 数学表达式，如 "2 + 3 * 4"

        返回:
            计算结果
        """
        try:
            result = eval(expression)
            return f"计算结果: {result}"
        except Exception as e:
            return f"计算错误: {e}"

    # 工具 2：数据查询
    @tool
    def query_sales_data(region: str) -> str:
        """
        查询指定地区的销售数据。

        参数:
            region: 地区名称（如 "华东"、"华南"、"华北" 等）

        返回:
            销售数据摘要
        """
        sales_db = {
            "华东": {"revenue": 1500000, "orders": 3200, "growth": 15.5},
            "华南": {"revenue": 1200000, "orders": 2800, "growth": 12.3},
            "华北": {"revenue": 980000, "orders": 2100, "growth": 8.7},
            "西南": {"revenue": 750000, "orders": 1600, "growth": 18.2},
        }
        data = sales_db.get(region)
        if data:
            return (
                f"{region}销售数据:\n"
                f"  - 营收: ¥{data['revenue']:,}\n"
                f"  - 订单数: {data['orders']:,}\n"
                f"  - 增长率: {data['growth']}%"
            )
        return f"未找到 {region} 的销售数据"

    # 工具 3：增长率计算
    @tool
    def calculate_growth(current: float, previous: float) -> str:
        """
        计算增长率。

        参数:
            current: 当前值
            previous: 上期值

        返回:
            增长率百分比
        """
        if previous == 0:
            return "错误：上期值不能为 0"
        growth = ((current - previous) / previous) * 100
        return f"从 {previous} 到 {current} 的增长率为 {growth:.2f}%"

    # 初始化模型（带参数配置）
    model = init_chat_model(
        "doubao-seed-2.0-lite",
        model_provider="openai",
        temperature=0.3,  # 较低的温度，适合数据分析
        max_tokens=800,
        timeout=30,
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：timeout=30
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 设置请求超时时间（秒）。如果模型在 30 秒内
    # 没有返回结果，则抛出超时异常。防止程序无限等待。
    # 生产环境中建议始终设置超时。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 创建数据分析 Agent
    agent = create_agent(
        model=model,
        tools=[calculator, query_sales_data, calculate_growth],
        system_prompt="""你是一个专业的数据分析助手，擅长：
- 查询销售数据
- 进行数学计算
- 分析业务指标

请根据用户的问题，选择合适的工具进行分析，并给出专业建议。""",
    )

    # 测试场景 1：查询销售数据
    # print("\n--- 测试 1：查询华东地区销售数据 ---")
    # result1 = agent.invoke(
    #     {"messages": [("user", "帮我查询一下华东地区的销售情况")]}, config={"callbacks": [langfuse_handler]}
    # )
    # print(f"用户: 帮我查询一下华东地区的销售情况")
    # print(f"AI: {result1['messages'][-1].content}")

    # # 测试场景 2：计算增长
    # print("\n--- 测试 2：计算增长 ---")
    # result2 = agent.invoke(
    #     {"messages": [("user", "如果上期营收是 100 万，本期是 150 万，增长率是多少？")]},
    #     config={"callbacks": [langfuse_handler]},
    # )
    # print(f"用户: 如果上期营收是 100 万，本期是 150 万，增长率是多少？")
    # print(f"AI: {result2['messages'][-1].content}")

    # 测试场景 3：综合分析（流式输出）
    print("\n--- 测试 3：综合分析（流式输出）---")
    print("用户: 对比华东和华南的销售数据，哪个更好？")
    print("\nAI: ", end="", flush=True)

    for chunk in agent.stream(
        {"messages": [("user", "对比华东和华南的销售数据，分析哪个地区表现更好")]},
        stream_mode="messages",
        version="v2",
        config={"callbacks": [langfuse_handler]},
    ):
        print(chunk)
        # msg = chunk["data"][0]
        # if msg.content:
        #     print(msg.content, end="", flush=True)

    print("\n\n--- 分析完成 ---")

if __name__ == "__main__":
    example_5()
