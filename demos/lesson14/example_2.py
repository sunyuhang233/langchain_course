"""
Lesson 14 - 示例 2：复杂工作流编排
源文件: lesson14_langgraph_practice.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
import os
load_dotenv()
langfuse_handler = CallbackHandler()

def example_2():
    """
    示例 2：复杂工作流编排

    难度：⭐⭐ 进阶篇
    目标：使用 LangGraph 编排多步骤的复杂工作流
    知识点：
      - 多节点工作流
      - 条件分支
      - 状态传递
    """
    print("\n===== 示例 2：复杂工作流编排 =====")

    from langchain.agents import create_agent
    from langchain.tools import tool

    @tool
    def classify_query(query: str) -> str:
        """对用户查询进行分类。"""
        query_lower = query.lower()
        if any(kw in query_lower for kw in ["怎么", "如何", "配置", "安装", "代码", "报错"]):
            return "technical"
        elif any(kw in query_lower for kw in ["价格", "购买", "优惠", "推荐", "比较"]):
            return "product"
        elif any(kw in query_lower for kw in ["退货", "退款", "维修", "投诉", "订单"]):
            return "support"
        return "general"

    @tool
    def get_technical_answer(query: str) -> str:
        """获取技术问题的答案。"""
        tech_db = {
            "安装": "安装步骤：1) 下载安装包；2) 运行安装程序；3) 完成配置；4) 验证安装。",
            "配置": "配置指南：请参考官方文档的配置章节。",
            "报错": "错误排查：1) 查看日志；2) 检查配置；3) 确认依赖版本。",
        }
        for keyword, answer in tech_db.items():
            if keyword in query:
                return answer
        return "暂未找到相关技术解答。"

    @tool
    def get_product_info(query: str) -> str:
        """获取产品信息。"""
        product_db = {
            "基础版": {"name": "基础版", "price": 99, "features": ["核心功能", "基础支持"]},
            "专业版": {"name": "专业版", "price": 299, "features": ["全部功能", "优先支持"]},
            "企业版": {"name": "企业版", "price": 999, "features": ["定制功能", "专属支持"]},
        }
        results = []
        for name, info in product_db.items():
            if name in query or "版" in query:
                results.append(f"{info['name']}: ¥{info['price']}/月，功能：{', '.join(info['features'])}")
        return "\n\n".join(results) if results else "未找到相关产品。"

    @tool
    def create_support_ticket(query: str, priority: str = "medium") -> str:
        """创建售后工单。"""
        import random

        ticket_id = f"TK-{random.randint(10000, 99999)}"
        eta_map = {"low": "48 小时", "medium": "24 小时", "high": "4 小时"}
        return f"工单已创建！编号：{ticket_id}，预计处理时间：{eta_map.get(priority, '24 小时')}"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建工作流 Agent
    workflow_agent = create_agent(
        model=model,
        tools=[classify_query, get_technical_answer, get_product_info, create_support_ticket],
        checkpointer=InMemorySaver(),
        system_prompt="""你是一个智能客服路由系统。
工作流程：
1. 使用 classify_query 对用户查询进行分类
2. 根据分类结果选择对应工具：
   - technical -> get_technical_answer
   - product -> get_product_info
   - support -> create_support_ticket""",
    )

    # 测试
    print("\n--- 测试：产品咨询 ---")
    config = {"configurable": {"thread_id": "workflow-session-001"}, "callbacks": [langfuse_handler]}

    result = workflow_agent.invoke(
        {"messages": [("user", "专业版有什么功能？价格多少？")]},
        config=config,
    )
    print(f"用户：专业版有什么功能？价格多少？")
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
