"""
Lesson 06 - 示例 5：产品分析系统（真实 Chroma 检索）
源文件: lesson06_rag_system.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
import os
load_dotenv()
langfuse_handler = CallbackHandler()
vector_store = {}

def example_5():
    """
    示例 5：产品分析系统（真实 Chroma 检索）

    目标：创建基于向量检索的产品问答 Agent
    知识点：
      - 产品文档向量化
      - 语义检索（不仅仅是关键词匹配）
      - Agent 规划与多步检索
    """
    print("\n===== 示例 5：产品分析系统（真实 Chroma） =====")

    # 1. 准备产品文档
    product_docs = [
        Document(
            page_content="iPhone 15 搭载 A16 Bionic 芯片，6.1 英寸屏幕，4800 万像素相机，售价 5999 元起。",
            metadata={"product": "iPhone"},
        ),
        Document(
            page_content="iPhone 15 Pro 搭载 A17 Pro 芯片，钛金属机身，5 倍长焦，售价 7999 元起。",
            metadata={"product": "iPhone Pro"},
        ),
        Document(
            page_content="MacBook Air M3 搭载 M3 芯片，18 小时续航，无风扇设计，售价 8999 元起。",
            metadata={"product": "MacBook"},
        ),
        Document(
            page_content="MacBook Pro M3 Pro 搭载 M3 Pro 芯片，18GB 内存，XDR 屏幕，售价 12999 元起。",
            metadata={"product": "MacBook Pro"},
        ),
        Document(
            page_content="iPad Air M2 搭载 M2 芯片，11 英寸 Liquid Retina 屏幕，支持 Apple Pencil Pro。",
            metadata={"product": "iPad"},
        ),
    ]

    # 2. 初始化 Embeddings
    embeddings = OpenAIEmbeddings(
        model="text-embedding-v4",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=os.environ.get("DASHSCOPE_API_KEY"),
        check_embedding_ctx_length=False,
    )

    # 3. 创建产品向量库
    product_store = Chroma.from_documents(product_docs, embeddings, collection_name="products_demo")

    # 4. 定义检索工具
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 为了代码的通用性和稳定性，我们手动将 Retriever 封装为 Tool。
    # 这样能更好地控制返回格式，且不依赖特定版本。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 首先创建检索器 (Retriever)
    retriever = product_store.as_retriever(
        search_type="similarity_score_threshold", search_kwargs={"k": 2, "score_threshold": 0.5}
    )  # 返回最相关的 2 个文档

    # 将 Retriever 包装为 Tool
    @tool
    def search_product_info(query: str) -> str:
        """
        查询苹果产品的规格、价格和特性信息。

        参数:
            query: 用户的问题（如 "iPhone 多少钱", "MacBook 的芯片"）

        返回:
            相关产品文档内容
        """
        # 使用 retriever.invoke 进行语义检索
        docs = retriever.invoke(query)
        if not docs:
            return "未找到相关产品。"
        return "\n".join([f"- {doc.page_content}" for doc in docs])

    # 5. 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 6. 创建产品顾问 Agent
    agent = create_agent(
        model=model,
        tools=[search_product_info],
        system_prompt="""你是一个专业的苹果产品顾问。
根据用户的问题，使用 search_product_info 工具查询准确的产品参数和价格。
基于检索到的信息回答用户，不要编造数据。""",
    )

    # 7. 测试
    print("\n--- 测试 1：价格查询 ---")
    result1 = agent.invoke(
        {"messages": [("user", "iPhone 15 Pro 的价格是多少？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：跨产品对比（语义理解） ---")
    # 测试语义匹配：用户问 "笔记本"，系统应该检索到 "MacBook"
    result2 = agent.invoke(
        {"messages": [("user", "推荐一款适合办公的轻薄笔记本，价格 9000 左右")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_5()
