"""
Lesson 06 - 示例 3：Chroma 详解 - 持久化、多集合、常用方法
源文件: lesson06_rag_system.py (example_3)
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

def example_3():
    """
    示例 3：Chroma 详解 - 持久化、多集合、常用方法

    目标：深入学习 Chroma 向量数据库的核心功能
    知识点：
      - 持久化存储
      - 多集合管理
      - 常用方法演示
      - Chroma vs FAISS 对比
    """
    print("\n===== 示例 3：Chroma 详解 - 持久化、多集合、常用方法 =====")

    embeddings = OpenAIEmbeddings(
        model="text-embedding-v4",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        api_key=os.environ.get("DASHSCOPE_API_KEY"),
        check_embedding_ctx_length=False,
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 一、持久化存储演示
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n--- 持久化存储演示 ---")
    print(
        """
Chroma 默认将数据存储在内存中，程序退出后数据丢失。
要持久化保存，只需传入 persist_directory 参数：

  vectorstore = Chroma(
      persist_directory="./chroma_db",
      collection_name="my_collection",
      embedding_function=embeddings,
  )
  数据自动保存到 ./chroma_db/

磁盘存储结构：
  ./chroma_db/
  ├── chroma.sqlite3     ← SQLite 数据库（元数据、向量）
  └── *.bin              ← 向量索引文件
"""
    )

    # 创建持久化的 Chroma 实例
    # 只需要传入 persist_directory 即可自动持久化
    persistent_store = Chroma(
        persist_directory="./chroma_db",
        collection_name="demo_persistent",
        embedding_function=embeddings,
    )

    # 添加文档并持久化
    demo_docs = [
        Document(page_content="持久化数据可以跨会话保存。", metadata={"type": "demo"}),
        Document(page_content="Chroma 使用 SQLite 存储元数据。", metadata={"type": "demo"}),
    ]
    persistent_store.add_documents(demo_docs)
    print(f"已添加 {len(demo_docs)} 条文档到持久化存储。")

    # 验证：重新查询
    results = persistent_store.similarity_search("数据存储", k=1)
    print(f"查询结果: {results[0].page_content if results else '无结果'}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 二、多集合管理
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #      """
    # --- 多集合管理 ---

    # 一个项目可以有多个向量库，共享同一个底层数据库，
    # 但通过 collection_name 实现数据隔离。

    # 典型场景：
    #   - faq_store：FAQ 问答知识
    #   - product_store：产品文档
    #   - support_store：客服工单知识
    # """

    faq_store = Chroma(
        persist_directory="./chroma_db",
        collection_name="faq",
        embedding_function=embeddings,
    )

    product_store = Chroma(
        persist_directory="./chroma_db",
        collection_name="products",
        embedding_function=embeddings,
    )

    # FAQ 集合添加文档
    faq_docs = [
        Document(page_content="如何重置密码？请在设置页面点击「忘记密码」。", metadata={"category": "账户"}),
        Document(page_content="如何升级会员？访问官网的订阅页面即可操作。", metadata={"category": "付费"}),
        Document(page_content="支持哪些支付方式？支持支付宝、微信、信用卡。", metadata={"category": "付费"}),
    ]
    faq_store.add_documents(faq_docs)
    print(f"FAQ 集合：已添加 {len(faq_docs)} 条文档")

    # 产品集合添加文档
    product_docs = [
        Document(page_content="Pro 版支持无限协作和高级分析功能。", metadata={"product": "Pro"}),
        Document(page_content="基础版免费使用，适合个人开发者。", metadata={"product": "Basic"}),
    ]
    product_store.add_documents(product_docs)
    print(f"产品集合：已添加 {len(product_docs)} 条文档")

    # 跨集合检索验证：数据完全隔离
    print("\n--- FAQ 搜索「支付」 ---")
    faq_results = faq_store.similarity_search("支付", k=2)
    for doc in faq_results:
        print(f"  [{doc.metadata.get('category', '未知')}] {doc.page_content}")

    print("\n--- 产品搜索「免费版」 ---")
    product_results = product_store.similarity_search("免费版", k=2)
    for doc in product_results:
        print(f"  [{doc.metadata.get('product', '未知')}] {doc.page_content}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 三、常用方法演示
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print(
        """
--- 常用方法演示 ---

Chroma 提供以下常用 API：
  1. get()          → 查询全部数据
  2. count()        → 查看文档总数
  3. peek(n)        → 预览前 n 条
  4. similarity_search(query, filter=...) → 带过滤的搜索
  5. add_documents() → 添加新文档
  6. delete(ids=...)  → 删除指定文档
"""
    )

    # 1. 查询全部
    print("1. get() - 查询全部数据")
    all_data = faq_store.get()
    print(f"   返回字段: {list(all_data.keys())}")

    # 2. 查看总数
    print("\n2. count() - 查看文档总数")
    count = faq_store._collection.count()
    print(f"   FAQ 集合共有 {count} 条文档")

    # 3. 预览
    print("\n3. peek() - 预览前 2 条")
    peek_result = faq_store._collection.peek(2)
    print(f"   预览文档数: {len(peek_result.get('documents', []))}")

    # 4. 带元数据过滤的搜索
    print("\n4. similarity_search with filter - 元数据过滤搜索")
    filtered_results = faq_store.similarity_search("方法", k=3, filter={"category": "付费"})
    print(f"   过滤条件: category=付费, 结果数: {len(filtered_results)}")
    for doc in filtered_results:
        print(f"   - {doc.page_content}")

    # 5. 添加新文档
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # add_documents() 的 ids 参数说明
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ids 是文档在 Chroma 中的唯一标识符。
    #
    # 1. 不传 ids（默认）：
    #    Chroma 会自动生成 UUID。
    #    即使内容完全相同，也会当作新文档存储（可能导致重复）。
    #
    # 2. 传入 ids（自定义）：
    #    使用你提供的 ID 作为唯一标识。
    #    如果 ID 已存在，Chroma 会**覆盖**原内容（Upsert 机制）。
    #    这是实现数据去重和更新旧数据的最有效方式。
    #
    # 3. 精确定位：
    #    后续可通过该 ID 快速删除 (delete(ids=[...])) 或更新文档。
    #
    # 示例：
    #   faq_store.add_documents([new_doc])
    #   # 未传 ids，自动生成 UUID 并插入
    #
    #   faq_store.add_documents([new_doc], ids=["custom_id_001"])
    #   # 传入自定义 ID，若 ID 已存在则覆盖，若不存在则新增
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print("\n5. add_documents() - 添加新文档")
    new_doc = Document(page_content="如何联系客服？发送邮件到 support@example.com。", metadata={"category": "账户"})
    faq_store.add_documents([new_doc])  # 默认自动生成 UUID
    new_count = faq_store._collection.count()
    print(f"   添加后总数: {new_count} 条")

    # 6. 删除文档（演示 - 创建临时集合）
    print("\n6. delete() - 删除文档")
    temp_store = Chroma(
        persist_directory="./chroma_db",
        collection_name="temp_demo",
        embedding_function=embeddings,
    )
    temp_store.add_documents(
        [
            Document(page_content="这是一条临时数据", metadata={"temp": True}),
        ]
    )
    print(f"   删除前: {temp_store._collection.count()} 条")
    temp_data = temp_store.get()
    if temp_data.get("ids"):
        temp_store.delete(ids=[temp_data["ids"][0]])
        print(f"   删除后: {temp_store._collection.count()} 条")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 五、数据去重（Deduplication）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print(
        """
--- 数据去重（Deduplication） ---

Chroma 本身**不自动**根据内容去重。它通过 ID 识别文档：
  - 如果添加相同 ID 的文档 → 会**覆盖**原有内容
  - 如果添加不同 ID 但相同内容 → 会**重复存储**

去重策略有以下三种：
"""
    )

    # 策略 1：手动检查内容是否存在
    print("策略 1：手动检查内容（通过 get() 遍历对比）")
    check_store = Chroma(
        persist_directory="./chroma_db1",
        collection_name="dedup_check",
        embedding_function=embeddings,
    )
    # 先添加一些数据
    check_store.add_documents(
        [
            Document(page_content="策略 1Python 是一门编程语言", metadata={"source": "a"}),
        ]
    )
    # 添加前检查
    new_doc = Document(page_content="策略 1Python 是一门编程语言", metadata={"source": "b"})
    existing = check_store.get()
    # get() 返回的 "documents" 是字符串列表，直接对比内容
    is_dup = any(d == new_doc.page_content for d in existing.get("documents", []))
    if is_dup:
        print(f"  → 内容已存在，跳过: {new_doc.page_content[:30]}...")
    else:
        check_store.add_documents([new_doc])
        print(f"  → 新文档，已添加: {new_doc.page_content[:30]}...")
    print(f"  → 当前总数: {check_store._collection.count()} 条")

    # 策略 2：使用内容哈希作为 ID
    print("\n策略 2：内容哈希作为 ID（自动覆盖重复内容）")
    import hashlib

    def make_doc_id(text: str) -> str:
        """根据内容生成唯一 ID（类似 Git 的原理）"""
        return hashlib.md5(text.encode()).hexdigest()[:12]

    hash_store = Chroma(
        persist_directory="./chroma_db2",
        collection_name="dedup_hash",
        embedding_function=embeddings,
    )
    # 第一次添加
    doc1 = Document(page_content="策略 2langchain是一个好框架")
    doc1_id = make_doc_id(doc1.page_content)
    hash_store.add_documents([doc1], ids=[doc1_id])
    print(f"  → 添加 doc1 (ID: {doc1_id}): {doc1.page_content[:30]}...")

    # 第二次添加相同内容（ID 相同，会覆盖）
    doc1_dup = Document(page_content="策略 2langchain是一个好框架")
    doc1_dup_id = make_doc_id(doc1_dup.page_content)
    hash_store.add_documents([doc1_dup], ids=[doc1_dup_id])
    print(f"  → 添加重复 doc1_dup (ID: {doc1_dup_id}): 覆盖原数据")
    print(f"  → 当前总数: {hash_store._collection.count()} 条（未增加）")

    # 添加不同内容
    doc2 = Document(page_content="策略 2机器学习是 AI 的核心技术")
    doc2_id = make_doc_id(doc2.page_content)
    hash_store.add_documents([doc2], ids=[doc2_id])
    print(f"  → 添加 doc2 (ID: {doc2_id}): {doc2.page_content[:30]}...")
    print(f"  → 当前总数: {hash_store._collection.count()} 条")

    # 策略 3：先删除后添加（手动 Upsert）
    print("\n策略 3：先删除后添加（手动实现更新）")
    upsert_store = Chroma(
        persist_directory="./chroma_db3",
        collection_name="dedup_upsert",
        embedding_function=embeddings,
    )

    # 1. 添加原始文档
    upsert_store.add_documents(
        [
            Document(page_content="原始版本内容", metadata={"version": 1}),
        ]
    )
    data = upsert_store.get()
    original_id = data["ids"][0]
    print(f"  → 原始内容: {data['documents'][0]} (ID: {original_id[:8]}...)")
    print(f"  → 总数: {upsert_store._collection.count()} 条")

    # 2. 删除旧数据
    upsert_store.delete(ids=[original_id])
    print(f"  → 执行 delete 后: {upsert_store._collection.count()} 条")

    # 3. 添加新数据
    upsert_store.add_documents(
        [
            Document(page_content="更新后的内容", metadata={"version": 2}),
        ]
    )
    print(f"  → 执行 add 后: {upsert_store._collection.count()} 条")

    # 4. 验证结果
    final_data = upsert_store.get()
    print(f"  → 最终内容: {final_data['documents'][0]}")

    # 总结
    print(
        """
去重策略总结：
  策略             适用场景                    优缺点
  ──────────────────────────────────────────────────────
  手动检查内容     数据量小，需要精确控制        准确但性能差（全量遍历）
  内容哈希做 ID    中等数据量，内容驱动去重       高效，相同内容自动覆盖
  upsert（先删后加）已知 ID，需要更新已有数据     适合增量更新场景
  ──────────────────────────────────────────────────────

  推荐：使用「内容哈希做 ID」是最通用的去重方案。
"""
    )

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 四、Chroma vs FAISS 对比
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    print(
        """
--- Chroma vs FAISS 对比 ---

  对比项         Chroma               FAISS
  ──────────────────────────────────────────────
  持久化         ✅ 内置支持           ❌ 需手动 save/load
  元数据过滤     ✅ 原生支持            ❌ 需自行实现
  按 ID 查询     ✅ 内置                ❌ 不支持
  安装复杂度     简单（pip install）    需编译（某些平台复杂）
  检索速度       快                    极快（C++ 优化）
  多集合管理     ✅ collection 隔离     ❌ 需创建多个实例
  适用场景       开发/中小规模          大规模生产环境
  开源协议       MIT                  MIT
  ──────────────────────────────────────────────

  总结：
    - 开发和原型阶段：推荐 Chroma（开箱即用）
    - 大规模生产环境：推荐 FAISS 或云端方案
    - 需要元数据过滤/ID 查询：选 Chroma
    - 极致检索性能：选 FAISS
"""
    )

if __name__ == "__main__":
    example_3()
