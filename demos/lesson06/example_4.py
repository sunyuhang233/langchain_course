"""
Lesson 06 - 示例 4：RAG 对话系统（集成 Chroma 与记忆）
源文件: lesson06_rag_system.py (example_4)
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

def example_4():
    """
    示例 4：RAG 对话系统（集成 Chroma 与记忆）

    目标：构建带记忆的 RAG 对话系统，使用真实向量库
    知识点：
      - 真实文档嵌入与存储 (Chroma)
      - 多轮对话中的检索增强
      - 上下文保持 (InMemorySaver)
    """
    print("\n===== 示例 4：RAG 对话系统（真实 Chroma） =====")

    # 1. 准备真实的文档数据
    from langchain_core.documents import Document

    tech_docs = [
        Document(
            page_content="LangChain 是构建 LLM 应用的框架，提供 Agent、Chain、Tool 等组件。",
            metadata={"topic": "LangChain"},
        ),
        Document(page_content="Agent 是能自主决策的 AI 程序，结合 LLM 和工具完成任务。", metadata={"topic": "Agent"}),
        Document(page_content="RAG 是检索增强生成技术，先检索相关知识再生成回答。", metadata={"topic": "RAG"}),
        Document(page_content="Tool 是 Agent 可调用的函数，扩展 Agent 的能力边界。", metadata={"topic": "Tool"}),
        Document(page_content="Chain 是将多个步骤串联执行的 LLM 工作流。", metadata={"topic": "Chain"}),
    ]

    # 2. 初始化 Embeddings
    embeddings = OpenAIEmbeddings(
        model="text-embedding-v4",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=os.environ.get("DASHSCOPE_API_KEY"),
        check_embedding_ctx_length=False,
    )

    # 3. 创建 Chroma 向量库（模拟持久化，实际使用内存）
    vectorstore = Chroma.from_documents(tech_docs, embeddings, collection_name="tech_kb_demo")

    # 4. 定义检索工具（真实检索）
    @tool
    def retrieve_context(query: str) -> str:
        """
        从技术知识库检索上下文。

        参数:
            query: 查询关键词

        返回:
            检索到的相关文档内容
        """
        results = vectorstore.similarity_search(query, k=2)
        if not results:
            return "未找到相关信息"
        # 格式化输出以便模型阅读
        return "\n".join([f"[{doc.metadata.get('topic')}] {doc.page_content}" for doc in results])

    # 5. 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 6. InMemorySaver 详解：Agent 的“记忆”系统
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # InMemorySaver 是 LangGraph 提供的一种内存级检查点机制 (Checkpointer)。
    # 它的核心作用是：在多次 invoke() 调用之间，保持对话状态的连续性。
    #
    # 工作原理：
    #   1. 状态保存 (Save State)：
    #      每次 Agent 完成任务后，InMemorySaver 会将当前的状态（包括所有消息历史）
    #      保存在内存字典中，并使用 thread_id 作为 Key。
    #
    #   2. 状态加载 (Load State)：
    #      下一次调用 invoke() 时，如果提供了相同的 thread_id，
    #      InMemorySaver 会自动从内存中加载之前的状态。
    #      这意味着 Agent 可以“看到”之前的对话历史，从而实现多轮对话。
    #
    # 为什么 RAG 需要它？
    #   在 RAG 系统中，用户经常基于上一步的检索结果进行追问（例如：“它还有什么功能？”）。
    #   如果没有 InMemorySaver，每次调用都是全新的，Agent 不知道“它”指的是什么。
    #   有了它，Agent 就能结合历史记录（Context）和新检索到的知识（Knowledge）回答。
    #
    # 局限性：
    #   数据存储在 Python 进程的内存中，程序重启后数据丢失。
    #   生产环境建议替换为 PostgresSaver 或 RedisSaver。
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 6. 创建带记忆的 RAG Agent
    # checkpointer 参数告诉 Agent 使用 InMemorySaver 来管理状态
    agent = create_agent(
        model=model,
        tools=[retrieve_context],
        system_prompt="""你是一个技术文档助手。
使用检索工具获取准确信息后回答用户问题。
如果检索不到相关信息，请如实告知。""",
        checkpointer=InMemorySaver(),
    )

    # 7. 多轮对话测试
    # thread_id 用于标识特定的对话会话
    thread_config = {"configurable": {"thread_id": "rag_chat_real_1"}}

    print("\n--- 第一轮对话：询问基础概念 ---")
    result1 = agent.invoke(
        {"messages": [("user", "什么是 LangChain？")]},
        config={**thread_config, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result1['messages'][-1].content}")

    print("\n--- 第二轮对话：基于上下文追问 ---")
    # 这里用户问“它”，模型需要通过 InMemorySaver 知道指的是 LangChain
    result2 = agent.invoke(
        {"messages": [("user", "它的 Agent 是什么？")]},
        config={**thread_config, "callbacks": [langfuse_handler]},
    )
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
