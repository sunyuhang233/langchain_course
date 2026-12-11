"""
Lesson 06 - 示例 2：真实向量存储 - OpenAIEmbeddings + Chroma
源文件: lesson06_rag_system.py (example_2)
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

def example_2():
    """
    示例 2：真实向量存储 - OpenAIEmbeddings + Chroma

    目标：演示简洁的 RAG 流程
    知识点：
      - 文档 → 嵌入 → 向量存储 → 检索 → Agent
    """
    print("\n===== 示例 2：真实向量存储 - OpenAIEmbeddings + Chroma =====")

    # 1. 准备文档
    documents = [
        Document(
            page_content="Python 是一种流行的编程语言，广泛用于 Web 开发和数据分析。",
            metadata={"topic": "编程"},
        ),
        Document(
            page_content="机器学习是 AI 的核心技术，包括监督学习、无监督学习和强化学习。",
            metadata={"topic": "AI"},
        ),
        Document(
            page_content="Python 的 Flask 框架可以快速构建 REST API。",
            metadata={"topic": "编程"},
        ),
        Document(
            page_content="深度学习使用神经网络来处理复杂的数据模式。",
            metadata={"topic": "AI"},
        ),
        Document(
            page_content="数据库是存储和管理数据的系统，常见的有 MySQL、PostgreSQL。",
            metadata={"topic": "数据库"},
        ),
    ]

    # 2. 创建嵌入模型
    embeddings = OpenAIEmbeddings(
        model="text-embedding-v4",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=os.environ.get("DASHSCOPE_API_KEY"),
        check_embedding_ctx_length=False,
    )

    # 3. 创建 Chroma 向量存储（文档 → 嵌入 → 存储 一步完成）
    vectorstore = Chroma.from_documents(documents, embeddings)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # similarity_search() 参数说明
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # vectorstore.similarity_search(query, k=4, filter=None, where_document=None)
    #
    #   query (str):         搜索关键词（自动转为向量）
    #   k (int):             返回最相关的 k 个文档（默认 4）
    #   filter (dict):       元数据过滤条件
    #     示例: {"topic": "编程"}        → 只返回编程类
    #           {"topic": "AI", "level": "入门"}  → 多条件 AND
    #   where_document (dict): 文档内容过滤
    #     示例: {"$contains": "Python"}  → 内容必须包含 Python
    #
    # 返回值: list[Document]
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 4. 基础相似度搜索
    print("\n--- 相似度搜索（基础） ---")
    results = vectorstore.similarity_search("Python 编程", k=2)
    for i, doc in enumerate(results, 1):
        print(f"{i}. [{doc.metadata.get('topic', '未知')}] {doc.page_content}")

    # 5. filter 元数据过滤
    print("\n--- 元数据过滤（filter） ---")
    filtered = vectorstore.similarity_search("Python", k=2, filter={"topic": "编程"})
    for doc in filtered:
        print(f"  [{doc.metadata['topic']}] {doc.page_content}")

    # 6. where_document 内容过滤
    print("\n--- 文档内容过滤（where_document） ---")
    # $contains: 文档内容必须包含指定文本
    content_filtered = vectorstore.similarity_search(
        "编程",
        k=2,
        where_document={"$contains": "Flask"},
    )
    print("$contains 'Flask':")
    for doc in content_filtered:
        print(f"  [{doc.metadata['topic']}] {doc.page_content}")

    # $not_contains: 文档内容不能包含指定文本
    not_contains = vectorstore.similarity_search(
        "技术",
        k=2,
        where_document={"$not_contains": "数据库"},
    )
    print("$not_contains '数据库':")
    for doc in not_contains:
        print(f"  [{doc.metadata['topic']}] {doc.page_content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # as_retriever() 参数说明
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # vectorstore.as_retriever(search_type="similarity", search_kwargs={...})
    # 将向量存储包装为 LangChain Retriever 对象。
    # Retriever 可以直接作为工具传给 Agent 使用。
    #
    # search_type（检索策略，3 种）：
    #   "similarity"（默认）
    #     → 普通向量相似度搜索，返回最相关的 k 个文档
    #   "mmr"（Maximal Marginal Relevance）
    #     → 在相关性和多样性之间平衡，避免返回相似内容
    #   "similarity_score_threshold"
    #     → 只返回相似度分数超过阈值的结果
    #
    # search_kwargs（按 search_type 不同而不同）：
    #   通用参数：
    #     "k": 2,                    # 返回文档数量（默认 4）
    #     "filter": {"topic": "编程"},  # 元数据过滤
    #
    #   MMR 模式额外参数：
    #     "fetch_k": 20,             # 初始候选数量（默认 20）
    #     "lambda_mult": 0.5,        # 多样性参数（0-1）
    #       0 = 最多样，1 = 最相似，默认 0.5
    #
    #   score_threshold 模式额外参数：
    #     "score_threshold": 0.5,    # 最低相似度阈值（0-1）
    #       只有相似度 > 0.5 的结果才返回
    #
    # 返回值: VectorStoreRetriever 对象
    #   - 有 invoke(query) 方法，返回 list[Document]
    #   - 可直接作为 Agent 的工具使用
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 5. 创建检索器（包装为 Retriever）

    # a. 基础模式（similarity）
    print("\n--- 检索器 a：基础模式（similarity） ---")
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
    docs = retriever.invoke("Python 编程")
    for doc in docs:
        print(f"  [{doc.metadata.get('topic')}] {doc.page_content}")

    # b. MMR 模式（多样性）
    print("\n--- 检索器 b：MMR 模式（fetch_k=5, lambda_mult=0.3） ---")
    mmr_retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 2, "fetch_k": 5, "lambda_mult": 0.3},
    )
    docs = mmr_retriever.invoke("Python")
    for doc in docs:
        print(f"  [{doc.metadata.get('topic')}] {doc.page_content}")

    # c. score_threshold 模式（最低相似度阈值）
    print("\n--- 检索器 c：score_threshold 模式（阈值 0.6） ---")
    threshold_retriever = vectorstore.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs={"k": 2, "score_threshold": 0.6},
    )
    docs = threshold_retriever.invoke("Python")
    if docs:
        for doc in docs:
            print(f"  [{doc.metadata.get('topic')}] {doc.page_content}")
    else:
        print("  无满足阈值的结果")

    # d. 带 filter 的检索器
    print("\n--- 检索器 d：带元数据过滤 ---")
    filtered_retriever = vectorstore.as_retriever(
        search_kwargs={"k": 2, "filter": {"topic": "编程"}},
    )
    docs = filtered_retriever.invoke("AI 技术")
    print("（即使搜索 'AI 技术'，也只返回编程类结果）")
    for doc in docs:
        print(f"  [{doc.metadata.get('topic')}] {doc.page_content}")

    # 6. 检索工具
    @tool
    def search_documents(query: str) -> str:
        """
        搜索相关文档。

        参数:
            query: 搜索关键词

        返回:
            相关文档内容
        """
        docs = retriever.invoke(query)

        if not docs:
            return f"未找到关于 '{query}' 的文档"

        output = f"找到 {len(docs)} 个相关文档:\n"
        for i, doc in enumerate(docs, 1):
            output += f"{i}. [{doc.metadata.get('topic', '未知')}] {doc.page_content}\n"
        return output

    # 7. 创建 Agent（集成检索工具）
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0)

    agent = create_agent(
        model=model,
        tools=[search_documents],
        system_prompt="""你是一个知识库助手，基于检索到的文档回答问题。
如果文档中没有相关信息，请说明"知识库中暂无相关信息"。""",
    )

    print("\n--- 测试 1：语义检索（Python 相关） ---")
    result1 = agent.invoke(
        {"messages": [("user", "Python 可以用来做什么？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 测试 2：语义检索（AI 相关） ---")
    result2 = agent.invoke(
        {"messages": [("user", "机器学习包括哪些技术？")]},
        config={"callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_2()
