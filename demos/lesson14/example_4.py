"""
Lesson 14 - 示例 4：基于 Milvus 的生产级 RAG Agent
源文件: lesson14_langgraph_practice.py (example_4)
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

def example_4():
    """
        示例 4：基于 Milvus 的生产级 RAG Agent

        难度：⭐⭐⭐⭐ 高级篇
        目标：掌握向量存储的基本使用
        知识点：
          - Milvus 向量数据库连接
          - 文档存储（add_documents）
          - 相似度搜索（similarity_search）

    ================================================================================
    【版本兼容性说明】
    ================================================================================

    推荐版本组合：
        langchain-milvus: 0.2.2
        pymilvus: 2.5.x (>=2.5.7, <2.6)

    安装命令：
        pip install "langchain-milvus==0.2.2" "pymilvus>=2.5.7,<2.6"

    原因：
        langchain-milvus 0.3.x 要求 pymilvus>=2.6.0，但 pymilvus 2.6 引入了新的
        MilvusClient API，与旧的 Collection ORM API 连接管理方式不兼容，导致
        langchain-milvus 内部调用时出现 "should create connection first" 错误。

        降级到 pymilvus 2.5.x 可避免此问题，无需额外 workaround 代码。

    不推荐组合：
        langchain-milvus: 0.3.3 + pymilvus: 2.6.x
        原因：需要在每次创建 Milvus 实例前手动注册连接 alias，代码复杂

    ================================================================================
    RAG 生产级向量数据库选型对比（2026 年主流开源方案）
    ================================================================================

    ┌──────────────┬─────────────┬──────────────┬─────────────┬─────────────┬─────────────┬─────────────┐
    │   数据库     │   GitHub    │   性能       │   可扩展性   │   成本      │   部署方式   │   适用场景   │
    │              │   Stars     │              │              │             │             │             │
    ├──────────────┼─────────────┼──────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
    │ Milvus       │ 28k+        │ ⭐⭐⭐⭐⭐      │ ⭐⭐⭐⭐⭐     │ 低          │ 自托管/云   │ 大规模生产   │
    │ (Zilliz)     │             │ 毫秒级检索    │ 分布式架构   │             │             │ 企业级       │
    │              │             │              │ 十亿级向量   │             │             │             │
    │ 特点：       │ 专为向量设计、支持多种索引（IVF/HNSW）、云原生架构、最活跃的开源社区          │
    │ 优势：       │ 高性能、可扩展到十亿级向量、Zilliz Cloud 托管选项、完善的企业支持            │
    │ 劣势：       │ 自托管运维成本高、架构复杂、学习曲线陡峭                                    │
    │ GitHub:      │ https://github.com/milvus-io/milvus                                        │
    ├──────────────┼─────────────┼──────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
    │ Qdrant       │ 9k+         │ ⭐⭐⭐⭐       │ ⭐⭐⭐⭐      │ 低          │ 自托管/云   │ 开发者友好   │
    │              │             │ 毫秒级检索    │ 集群部署     │             │             │ 快速迭代     │
    │ 特点：       │ Rust 编写、性能优秀、支持 Payload 过滤、gRPC/REST API、内存效率高            │
    │ 优势：       │ 部署简单、过滤查询性能强、本地优先、开发者体验好                            │
    │ 劣势：       │ 生态相对较新、社区规模小于 Milvus                                         │
    │ GitHub:      │ https://github.com/qdrant/qdrant                                           │
    ├──────────────┼─────────────┼──────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
    │ Weaviate     │ 11k+        │ ⭐⭐⭐⭐       │ ⭐⭐⭐⭐      │ 低/中       │ 自托管/云   │ 中大型项目   │
    │              │             │ 亚秒级检索    │ 水平扩展     │             │             │ 需要定制     │
    │ 特点：       │ 支持混合检索（向量 + 关键词）、GraphQL 查询、多模态支持、内置模块扩展         │
    │ 优势：       │ 灵活部署、混合检索能力强、多模态支持、模块化架构                            │
    │ 劣势：       │ 运维复杂度高于全托管方案、资源消耗较大                                      │
    │ GitHub:      │ https://github.com/weaviate/weaviate                                       │
    ├──────────────┼─────────────┼──────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
    │ pgvector     │ 12k+        │ ⭐⭐⭐         │ ⭐⭐⭐       │ 低          │ PostgreSQL│ 已有 PG 架构  │
    │ (PG 扩展)     │             │ 秒级检索      │ 依赖 PG      │             │ 扩展        │ 中小规模     │
    │              │             │ (HNSW 优化)   │              │             │             │             │
    │ 特点：       │ PostgreSQL 扩展、SQL 兼容、ACID 事务、零额外组件                             │
    │ 优势：       │ 利用现有 PG 设施、支持混合查询（向量 + 关系型）、运维简单                     │
    │ 劣势：       │ 大规模性能瓶颈、索引构建慢、不适合超大规模向量检索                          │
    │ GitHub:      │ https://github.com/pgvector/pgvector                                       │
    ├──────────────┼─────────────┼──────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
    │ Redis Stack  │ 20k+        │ ⭐⭐⭐⭐       │ ⭐⭐⭐⭐      │ 低/中       │ 自托管/云   │ 缓存 + 向量   │
    │ (向量模块)    │             │ 毫秒级检索    │ 集群部署     │             │             │ 实时场景     │
    │ 特点：       │ 内存数据库、向量搜索模块、支持多种相似度度量、成熟生态                       │
    │ 优势：       │ 超低延迟、可作缓存层、一体两用（缓存 + 向量）                                │
    │ 劣势：       │ 内存成本高、大数据集不经济、持久化能力弱于专用数据库                        │
    │ GitHub:      │ https://github.com/redis/redis                                             │
    ├──────────────┼─────────────┼──────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
    │ Elasticsearch│ 70k+        │ ⭐⭐⭐         │ ⭐⭐⭐⭐⭐     │ 中/高       │ 自托管/云   │ 搜索 + 向量   │
    │ (向量插件)    │             │ 秒级检索      │ 成熟分布式   │             │             │ 已有 ES 架构  │
    │              │             │ (kNN 近似)    │              │             │             │             │
    │ 特点：       │ 全文搜索引擎、向量检索扩展、成熟生态、强大聚合能力                          │
    │ 优势：       │ 混合检索（关键词 + 向量）、已有 ES 设施复用、生态完善                       │
    │ 劣势：       │ 向量检索性能不如专用方案、资源消耗大、配置复杂                              │
    │ GitHub:      │ https://github.com/elastic/elasticsearch                                   │
    ├──────────────┼─────────────┼──────────────┼─────────────┼─────────────┼─────────────┼─────────────┤
    │ Chroma       │ 15k+        │ ⭐⭐          │ ⭐⭐        │ 低          │ 自托管      │ 原型/小项目  │
    │              │             │ 适合小规模   │ 有限         │             │             │ 学习演示     │
    │ 特点：       │ Python 优先、极简 API、内嵌模式、LangChain 深度集成                         │
    │ 优势：       │ 上手简单、适合本地开发、API 友好                                           │
    │ 劣势：       │ 生产环境不成熟、扩展性有限、社区活跃度下降                                  │
    │ 建议：       │ ❌ 不推荐用于生产环境                                                      │
    │ GitHub:      │ https://github.com/chroma-core/chroma                                      │
    └──────────────┴─────────────┴──────────────┴─────────────┴─────────────┴─────────────┴─────────────┘

    【选型建议】

    🏢 中大型企业/大规模生产:
       → Milvus（28k+ stars，十亿级向量，最成熟开源方案）

    ⚡ 高性能 + 开发者体验:
       → Qdrant（9k+ stars，Rust 编写，过滤查询性能强）

    🔍 混合检索需求（向量 + 关键词）:
       → Weaviate（11k+ stars，GraphQL，多模态支持）

    💾 已有 PostgreSQL 架构:
       → pgvector（12k+ stars，零额外组件）
       → 适合向量量 < 100 万的场景

    ⚡ 实时性要求高/缓存场景:
       → Redis Stack（20k+ stars，毫秒级响应）

    🔧 搜索驱动应用:
       → Elasticsearch（70k+ stars，全文 + 向量混合检索）

    ⚠️ 避免用于生产:
       → Chroma（15k+ stars，仅适合原型/学习）
       → FAISS（Facebook 开源，需自行封装，无持久化）

    【性能对比参考】（100 万向量，768 维度）
    - Milvus:        P99 < 30ms
    - Qdrant:        P99 < 50ms
    - Weaviate:      P99 < 100ms
    - pgvector:      P99 < 200ms (HNSW)
    - Redis Stack:   P99 < 20ms
    - Elasticsearch: P99 < 150ms
    - Chroma:        P99 > 500ms (不推荐大规模)

    【GitHub Stars 数据截至 2026 年 4 月】
    """
    print("\n===== 示例 4：基于 Milvus 的生产级 RAG Agent（基础演示）=====")

    from langchain_milvus import Milvus
    from langchain.agents import create_agent
    from langchain.tools import tool
    from langchain_core.documents import Document

    # 1. 初始化嵌入模型（4 种方法任选其一）
    embedding_model = init_embedding_model(method="dashscope")
    print("✅ 嵌入模型初始化成功")

    # 2. 初始化 Milvus 向量存储
    try:
        vector_store = Milvus(
            embedding_function=embedding_model,
            connection_args={"uri": "http://localhost:19530"},
            collection_name="test_langchain",
            drop_old=True,
            auto_id=True,
        )
        print("✅ Milvus 向量存储初始化成功")

        # 3. 添加测试数据（固定内容，不切割）
        test_docs = [
            Document(
                page_content="LangChain 是构建 LLM 应用的框架，提供 Agent、工具集成、记忆管理等组件。",
                metadata={"source": "langchain"},
            ),
            Document(
                page_content="RAG 是检索增强生成技术，流程：检索文档 -> 生成回答，可减少幻觉。",
                metadata={"source": "rag"},
            ),
            Document(
                page_content="Milvus 是开源向量数据库，支持十亿级向量检索，P99 延迟<30ms。",
                metadata={"source": "milvus"},
            ),
        ]
        vector_store.add_documents(test_docs)
        print(f"✅ 已添加 {len(test_docs)} 条文档")

        # 4. 测试相似度搜索（基础用法）
        results = vector_store.similarity_search("RAG", k=2)
        print(f"✅ 搜索 'RAG'，找到 {len(results)} 个结果:")
        for i, doc in enumerate(results):
            print(f"  {i+1}. {doc.page_content[:40]}...")

        # 5. 清理
        # vector_store.drop()
        # print("✅ 测试完成，已清理")

    except Exception as e:
        print(f"❌ 连接失败：{e}")
        return

    # 6. 创建 RAG Agent（使用模拟知识库）
    knowledge_base_docs = [
        Document(
            page_content="LangChain 是一个用于构建大语言模型应用的开源框架。它提供了 Agent 架构、工具集成、记忆管理等核心组件。",
            metadata={
                "title": "LangChain 框架介绍",
                "source": "https://python.langchain.com/docs/introduction",
                "doc_id": "langchain",
            },
        ),
        Document(
            page_content="RAG（Retrieval-Augmented Generation）是一种结合检索和生成的技术。工作流程：1) 用户提问 -> 2) 检索相关文档 -> 3) 将文档作为上下文 -> 4) 生成回答。",
            metadata={"title": "RAG 检索增强生成", "source": "https://python.langchain.com/docs/rag", "doc_id": "rag"},
        ),
        Document(
            page_content="Agent 是结合 LLM 和工具的智能代理系统。核心能力：推理（Reasoning）和工具调用（Tool Calling）。",
            metadata={
                "title": "Agent 智能代理",
                "source": "https://langchain-ai.github.io/langgraph/",
                "doc_id": "agent",
            },
        ),
        Document(
            page_content="Tool 是 Agent 可以调用的函数，用于执行具体操作。定义方式：使用 @tool 装饰器，提供清晰的文档字符串。",
            metadata={"title": "Tool 工具定义", "source": "https://python.langchain.com/docs/tools", "doc_id": "tool"},
        ),
    ]

    # 模拟知识库
    knowledge_base = {
        doc.metadata["doc_id"]: {
            "title": doc.metadata["title"],
            "content": doc.page_content,
            "source": doc.metadata["source"],
        }
        for doc in knowledge_base_docs
    }

    @tool
    def search_knowledge_base(query: str, top_k: int = 2) -> str:
        """在知识库中检索相关文档。"""
        # 简单关键词匹配（演示用）
        query_lower = query.lower()
        results = []
        for doc_id, doc in knowledge_base.items():
            content_match = any(
                keyword in doc["content"].lower() for keyword in query_lower.split() if len(keyword) > 1
            )
            if content_match:
                results.append(doc)
        results = results[:top_k]
        if not results:
            return "未在知识库中找到相关内容。"
        return "\n\n".join([f"【{r['title']}】\n{r['content']}" for r in results])

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建 RAG Agent
    rag_agent = create_agent(
        model=model,
        tools=[search_knowledge_base],
        checkpointer=InMemorySaver(),
        system_prompt="""你是一个基于知识库的智能助手。
1. 先使用 search_knowledge_base 检索相关文档
2. 基于检索到的内容回答用户问题
3. 如果知识库中没有相关内容，如实告知用户""",
    )

    # 测试
    print("\n--- 测试：知识库问答 ---")
    config = {"configurable": {"thread_id": "rag-session-001"}, "callbacks": [langfuse_handler]}

    result = rag_agent.invoke(
        {"messages": [("user", "什么是 RAG？它的工作流程是什么？")]},
        config=config,
    )
    print(f"用户：什么是 RAG？它的工作流程是什么？")
    print(f"AI: {result['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
