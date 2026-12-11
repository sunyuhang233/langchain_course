"""
Lesson 14 - 示例 5：RAG + Agent 综合应用
源文件: lesson14_langgraph_practice.py (example_5)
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

def init_embedding_model(method: str = "dashscope"):
    """
    初始化嵌入模型

    参数:
        method: 初始化方法，可选值：
            - "dashscope": 阿里云 DashScope API（推荐，国内访问快）
            - "openai": OpenAI 官方 API
            - "init_embeddings": LangChain 通用 init_embeddings 函数
            - "ollama": 本地 Ollama 服务（免费，离线）

    返回:
        嵌入模型实例

    使用示例:
        embedding = init_embedding_model("dashscope")
    """
    if method == "dashscope":
        # 方法 1：阿里云 DashScope（推荐）
        from langchain_community.embeddings import DashScopeEmbeddings

        return DashScopeEmbeddings(
            model="text-embedding-v2",
            dashscope_api_key=os.environ.get("DASHSCOPE_API_KEY"),
        )

    elif method == "openai":
        # 方法 2：OpenAI 官方 API
        from langchain_openai import OpenAIEmbeddings

        return   OpenAIEmbeddings(
        model="text-embedding-v4",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=os.environ.get("DASHSCOPE_API_KEY"),
        check_embedding_ctx_length=False,
    )

    elif method == "init_embeddings":
        # 方法 3：LangChain 通用 init_embeddings 函数（兼容多提供商）
        from langchain.embeddings import init_embeddings

        return init_embeddings(
            model="text-embedding-v4",
            provider="openai",
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            api_key=os.environ.get("DASHSCOPE_API_KEY"),
            check_embedding_ctx_length=False,
        )

    # elif method == "ollama":
    #     # 方法 4：本地 Ollama 服务（免费，离线）
    #     from langchain_ollama import OllamaEmbeddings

    #     return OllamaEmbeddings(
    #         model="nomic-embed-text",
    #         base_url="http://localhost:11434",
    #     )

    else:
        raise ValueError(f"不支持的嵌入模型初始化方法：{method}")

def example_5():
    """
    示例 5：RAG + Agent 综合应用

    难度：⭐⭐⭐⭐⭐ 综合篇
    目标：掌握生产级 RAG 系统与 Agent 的结合应用
    知识点：
      - 文本切割策略（RecursiveCharacterTextSplitter）
      - 重叠 chunk 保持上下文连续性
      - 向量检索工具封装
      - Agent 使用 RAG 工具回答问题
      - 引用溯源
    """
    print("\n===== 示例 5：RAG + Agent 综合应用 =====")

    from langchain_milvus import Milvus
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain.agents import create_agent
    from langchain.tools import tool

    # =====================================================================
    # 阶段 1：构建知识库（文本切割 + 向量存储）
    # =====================================================================
    print("\n--- 阶段 1：构建知识库 ---")

    # 1. 初始化嵌入模型
    embedding_model = init_embedding_model(method="dashscope")
    print("✅ 嵌入模型初始化成功")

    try:
        # 2. 初始化 Milvus 向量存储
        vector_store = Milvus(
            embedding_function=embedding_model,
            connection_args={"uri": "http://localhost:19530"},
            collection_name="rag_agent_kb",
            drop_old=False,
            auto_id=True,
        )
        print("✅ Milvus 向量存储初始化成功")

        # 3. 准备知识库文档（模拟企业知识库）
        kb_articles = [
            {
                "title": "LangChain 框架介绍",
                "content": """LangChain 是一个用于构建大语言模型应用的开源框架。
它提供了 Agent 架构、工具集成、记忆管理等核心组件。
开发者可以使用 LangChain 快速构建对话机器人、数据分析工具等应用。
LangChain 支持多种模型提供商，包括 OpenAI、Anthropic、Google 等。
主要模块：Model I/O、Chains、Agents、Memory、Indexes。""",
            },
            {
                "title": "RAG 检索增强生成",
                "content": """RAG（Retrieval-Augmented Generation）是一种结合检索和生成的技术。
工作流程：1) 用户提问 -> 2) 检索相关文档 -> 3) 将文档作为上下文 -> 4) 生成回答。
优势：可以减少模型幻觉，提供基于事实的回答，支持引用溯源。
应用场景：知识库问答、客服系统、文档分析等。
关键组件：向量数据库、嵌入模型、检索器、生成模型。""",
            },
            {
                "title": "Agent 智能代理",
                "content": """Agent 是结合 LLM 和工具的智能代理系统。
核心能力：推理（Reasoning）和工具调用（Tool Calling）。
工作流程：接收用户输入 -> 决定使用哪些工具 -> 执行工具 -> 生成回复。
LangGraph 提供了可视化的 Agent 编排能力，支持复杂工作流。
常见 Agent 类型：Zero-shot ReAct、Plan-and-Solve、Multi-Agent。""",
            },
            {
                "title": "Milvus 向量数据库",
                "content": """Milvus 是开源向量数据库，专为 RAG 应用设计。
支持多种索引（IVF、HNSW），可实现十亿级向量的毫秒级检索。
部署方式：自托管（Docker/K8s）或 Zilliz Cloud 托管服务。
GitHub Stars: 28k+，是最活跃的开源向量数据库项目。
相似度度量：COSINE、L2、IP。""",
            },
            {
                "title": "文本切割最佳实践",
                "content": """文本切割是 RAG 系统中的关键步骤。
切割策略直接影响检索质量：chunk 太大会包含噪声，太小会丢失上下文。
推荐做法：使用重叠 chunk（overlap），保持语义连续性。
常用工具：RecursiveCharacterTextSplitter、CharacterTextSplitter。
推荐配置：chunk_size=200-500, chunk_overlap=10%-20%。""",
            },
        ]

        # =====================================================================
        # 4. 文本切割 + 添加元数据
        # =====================================================================
        print("\n--- 文本切割与入库 ---")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=150,
            chunk_overlap=30,
            separators=["\n", ".", ".", " ", ""],
        )

        # ---------------------------------------------------------------------
        # 【文本切割方法对比】
        # ---------------------------------------------------------------------
        # split_text vs split_documents 的区别:
        #
        # 方法               输入类型          返回类型          元数据处理
        # -----------------------------------------------------------------
        # split_text        str              List[str]        不支持元数据
        # split_documents   List[Document]   List[Document]   自动保留元数据
        # -----------------------------------------------------------------
        #
        # split_text 用法（当前使用）:
        #   chunks = text_splitter.split_text(text)
        #   docs = [Document(page_content=c, metadata={...}) for c in chunks]
        #   适用场景：纯文本切割，需要自定义元数据
        #
        # split_documents 用法:
        #   docs = [Document(page_content=text, metadata={...})]
        #   split_docs = text_splitter.split_documents(docs)
        #   适用场景：已有 Document，需要保留原文档元数据
        #   特点：每个 chunk 自动继承原文档的 metadata
        # ---------------------------------------------------------------------

        # 当前使用 split_text + 手动添加元数据（更灵活）
        all_docs = []
        for article in kb_articles:
            chunks = text_splitter.split_text(article["content"])
            for i, chunk in enumerate(chunks):
                all_docs.append(
                    Document(
                        page_content=chunk,
                        metadata={
                            "source_title": article["title"],
                            "chunk_id": i,
                        },
                    )
                )

        print(f"知识库文章数：{len(kb_articles)}")
        print(f"切割后 chunk 总数：{len(all_docs)}")

        # 5. 添加到向量存储
        vector_store.add_documents(all_docs)
        print(f"✅ 已添加 {len(all_docs)} 个 chunk 到向量库")

        # =====================================================================
        # 阶段 2：封装 RAG 检索工具
        # =====================================================================
        print("\n--- 阶段 2：封装 RAG 检索工具 ---")

        # ---------------------------------------------------------------------
        # 【向量检索方法对比】
        # ---------------------------------------------------------------------
        # 方法                      返回类型                  特点
        # -----------------------------------------------------------------
        # similarity_search         List[Document]           基础搜索，只返回文档
        # similarity_search_with_score  List[Tuple[Document, float]]  带相似度分数
        # similarity_search_by_vector   List[Document]           用向量搜索（非文本）
        # max_marginal_relevance_search List[Document]       MMR 去重搜索
        # -----------------------------------------------------------------
        #
        # similarity_search (最常用):
        #   results = vector_store.similarity_search(query, k=3)
        #   适用场景：简单检索，不需要分数过滤
        #
        # similarity_search_with_score (当前使用):
        #   results = vector_store.similarity_search_with_score(query, k=3)
        #   返回：[(doc1, 0.15), (doc2, 0.25), ...]
        #   分数说明：COSINE 距离，越低越相关（0=完全相同）
        #   适用场景：需要阈值过滤、排序、相关性展示
        #
        # similarity_search_by_vector:
        #   results = vector_store.similarity_search_by_vector(embedding, k=3)
        #   适用场景：已有预计算向量，避免重复 embedding
        #
        # max_marginal_relevance_search (MMR):
        #   results = vector_store.max_marginal_relevance_search(query, k=3)
        #   适用场景：需要结果多样性，避免返回相似 chunk
        # ---------------------------------------------------------------------

        @tool
        def search_knowledge_base(query: str, top_k: int = 3) -> str:
            """
            在知识库中检索相关文档。

            参数:
                query: 查询关键词
                top_k: 返回最相关的文档数量，默认 3 条

            返回:
                检索到的文档内容及来源
            """
            # 使用 similarity_search_with_score 获取带分数的结果
            # 分数可用于阈值过滤或相关性展示
            results = vector_store.similarity_search_with_score(query, k=top_k)

            if not results:
                return "未在知识库中找到相关内容。"

            # 格式化输出（包含来源）
            output_parts = []
            for doc, score in results:
                source = doc.metadata.get("source_title", "未知")
                print(f"【{source}】(相似度：{1-score:.2%})\n" f"{doc.page_content}")
                output_parts.append(f"【{source}】(相似度：{1-score:.2%})\n" f"{doc.page_content}")

            return "\n\n---\n\n".join(output_parts)

        print("✅ RAG 检索工具创建成功")

        # =====================================================================
        # 阶段 3：创建 RAG Agent
        # =====================================================================
        print("\n--- 阶段 3：创建 RAG Agent ---")

        # 初始化模型
        model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

        # 创建 Agent（使用 InMemorySaver 保存状态）
        rag_agent = create_agent(
            model=model,
            tools=[search_knowledge_base],
            checkpointer=InMemorySaver(),  # 使用 InMemorySaver（最新）
            system_prompt="""你是一个基于知识库的智能助手。

回答问题的流程：
1. 先使用 search_knowledge_base 检索相关文档
2. 基于检索到的内容回答用户问题
3. 如果知识库中没有相关内容，如实告知用户

注意：
- 回答时应引用知识库中的信息来源
- 不要编造知识库中没有的信息""",
        )

        print("✅ RAG Agent 创建成功")

        # =====================================================================
        # 阶段 4：测试 RAG Agent
        # =====================================================================
        print("\n--- 阶段 4：测试 RAG Agent ---")

        config = {"configurable": {"thread_id": "rag-agent-session-001"}, "callbacks": [langfuse_handler]}

        # 测试 1：知识库中有内容的问题
        print("\n【测试 1】RAG 相关的问题")
        result1 = rag_agent.invoke(
            {"messages": [("user", "什么是 RAG？它的工作流程是什么？")]},
            config=config,
        )
        print(f"用户：什么是 RAG？它的工作流程是什么？")
        print(f"AI: {result1['messages'][-1].content}")

        # 测试 2：Agent 相关的问题
        print("\n【测试 2】Agent 相关的问题")
        result2 = rag_agent.invoke(
            {"messages": [("user", "Agent 的核心能力是什么？")]},
            config=config,
        )
        print(f"用户：Agent 的核心能力是什么？")
        print(f"AI: {result2['messages'][-1].content}")

        # 测试 3：知识库外的问题（测试是否如实回答）
        print("\n【测试 3】知识库外的问题")
        result3 = rag_agent.invoke(
            {"messages": [("user", "量子计算的原理是什么？")]},
            config=config,
        )
        print(f"用户：量子计算的原理是什么？")
        print(f"AI: {result3['messages'][-1].content}")

        # 清理
        # vector_store.drop()
        # print("\n✅ RAG + Agent 演示完成，已清理")

    except Exception as e:
        print(f"❌ 失败：{e}")
        return

if __name__ == "__main__":
    example_5()
