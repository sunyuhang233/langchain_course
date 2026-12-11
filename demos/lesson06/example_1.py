"""
Lesson 06 - 示例 1：文档加载与分块
源文件: lesson06_rag_system.py (example_1)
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

def example_1():
    """
    示例 1：文档加载与分块

    目标：掌握文档处理的基础流程
    知识点：
      - 创建文档对象
      - 文本分块策略
      - chunk_size 和 chunk_overlap 的影响
    """
    print("\n===== 示例 1：文档加载与分块 =====")

    # 模拟文档内容
    raw_documents = [
        Document(
            page_content="""
            LangChain 是一个用于构建大语言模型应用的开源框架。
            它提供了丰富的组件和工具，帮助开发者快速构建 AI 应用。
            LangChain 的核心理念是将 LLM 与外部数据源和工具集成。
            主要组件包括：模型接口、提示词模板、索引组件、链式调用和代理。
            """,
            metadata={"source": "langchain_intro.txt", "section": "简介"},
        ),
        Document(
            page_content="""
            RAG（检索增强生成）是一种结合信息检索和文本生成的技术。
            它通过检索相关知识库，然后将检索结果作为上下文提供给 LLM。
            这样可以减少 LLM 的幻觉，提高回答的准确性。
            RAG 的典型应用场景包括：智能客服、知识库问答、文档摘要等。
            """,
            metadata={"source": "rag_guide.txt", "section": "RAG 概述"},
        ),
    ]
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 代码解释：Document 类
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangChain 中文档的标准表示，用于包装文本及其元数据。
    #
    # 属性：
    #   page_content: str  - 文档的实际文本内容
    #   metadata: dict    - 文档的附加信息（来源、章节、作者等）
    #
    # 用途：
    #   在 RAG 流程中贯穿始终：分块、嵌入、检索、返回结果
    #   都是 Document 对象，保证元数据不丢失
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 文本分块
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=100, chunk_overlap=20  # 每个 chunk 的字符数  # chunk 之间的重叠字符数
    )
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # RecursiveCharacterTextSplitter 参数详解
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # separators=["\n\n", "\n", " ", ""]（默认）
    #   按顺序尝试的分隔符列表，从左到右依次尝试：
    #   1. "\n\n" → 段落级分割
    #   2. "\n"   → 行级分割
    #   3. " "    → 单词级分割
    #   4. ""     → 字符级分割（兜底）
    #   如果前面的分隔符不能产生合适大小的块，
    #   就尝试下一个。
    #
    # keep_separator=True（默认）
    #   True:      分隔符保留在 chunk 中
    #   False:     分隔符被移除
    #   "start":   分隔符放在 chunk 开头
    #   "end":     分隔符放在 chunk 结尾
    #
    # is_separator_regex=False（默认）
    #   False: 分隔符是普通字符串（字面匹配）
    #   True:  分隔符是正则表达式
    #     例如: [r"[.!?\n]"] 匹配标点或换行
    #     例如: [r"\n#+ "] 匹配 Markdown 标题
    #
    # chunk_size=4000（默认）
    #   每个 chunk 的最大长度
    #
    # chunk_overlap=200（默认）
    #   相邻 chunk 的重叠字符数
    #   作用：防止关键信息被截断，提高检索命中率
    #
    # 示例：
    #   文本: "A" * 50 + "B" * 50
    #   chunk_size=30, chunk_overlap=10
    #
    #   Chunk 1: AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
    #   Chunk 2:          AAAAAAAAAABBBBBBBBBBBBBBBBBBBBBBBBBBBBBB
    #                     ↑ 10 个 A 是重叠部分
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    splits = text_splitter.split_documents(raw_documents)

    print(f"原文档数: {len(raw_documents)}")
    print(f"分块后: {len(splits)}")
    print("\n分块结果:")
    for i, split in enumerate(splits):
        print(f"\nChunk {i+1}:")
        print(f"  内容: {split.page_content}")
        print(f"  元数据: {split.metadata}")

if __name__ == "__main__":
    example_1()
