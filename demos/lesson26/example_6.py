"""
Lesson 26 - 示例 6：LangFuse 安装与配置指南
源文件: lesson26_langfuse_observability_testing.py (example_6)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os
import asyncio
load_dotenv()
model = init_chat_model("glm-5", model_provider="openai", temperature=0.3)

def example_6():
    """
    示例 6：LangFuse 安装与配置指南

    目标：掌握 LangFuse 的两种部署方式
    知识点：
      - 云服务配置
      - 自部署配置
      - LangChain 集成
      - 验证安装
    """
    print("\n===== 示例 6：LangFuse 安装与配置 =====")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangFuse 安装与配置指南
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # LangFuse 提供两种使用方式：
    #   1. 云服务（快速开始，无需运维）
    #   2. 自部署（数据完全可控，适合企业）
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 方式一：使用 LangFuse 云服务（推荐快速开始）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # 步骤 1：注册账号
    #   访问 https://cloud.langfuse.com 注册账号
    #
    # 步骤 2：创建项目并获取 API 密钥
    #   - 登录控制台 → Settings → API Keys
    #   - 创建新的 API Key，会生成两个密钥：
    #     LANGFUSE_PUBLIC_KEY：公开密钥（前端使用）
    #     LANGFUSE_SECRET_KEY：私密钥（后端使用）
    #
    # 步骤 3：安装 Python SDK
    #   pip install langfuse
    #
    # 步骤 4：配置环境变量
    #   # 在 .env 文件中添加：
    #   LANGFUSE_PUBLIC_KEY=pk-lf-xxxxxxxxxxxxxxxx
    #   LANGFUSE_SECRET_KEY=sk-lf-xxxxxxxxxxxxxxxx
    #   LANGFUSE_HOST=https://cloud.langfuse.com  # 云服务地址
    #
    # 步骤 5：在代码中使用
    #   from langfuse import Langfuse
    #
    #   # 自动读取环境变量
    #   langfuse = Langfuse()
    #
    #   # 或者手动配置
    #   langfuse = Langfuse(
    #       public_key="pk-lf-...",
    #       secret_key="sk-lf-...",
    #       host="https://cloud.langfuse.com"
    #   )
    #
    # 步骤 6：与 LangChain 集成
    #   from langfuse.callback import CallbackHandler
    #
    #   # 创建回调处理器
    #   langfuse_handler = CallbackHandler()
    #
    #   # 在 invoke 时使用
    #   result = agent.invoke(
    #       {"input": "你好"},
    #       config={"callbacks": [langfuse_handler]}
    #   )
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 方式二：自部署 LangFuse（适合企业/数据敏感场景）
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # 系统要求：
    #   - Docker & Docker Compose
    #   - 最低配置：2 CPU / 4GB RAM
    #   - 推荐配置：4 CPU / 8GB RAM
    #
    # 步骤 1：克隆仓库
    #   git clone https://github.com/langfuse/langfuse.git
    #   cd langfuse
    #
    # 步骤 2：启动服务
    #   # 使用 Docker Compose（包含 PostgreSQL、ClickHouse）
    #   docker compose up -d
    #
    #   # 或者使用 Kubernetes（生产环境推荐）
    #   kubectl apply -f k8s/
    #
    # 步骤 3：访问控制台
    #   默认地址：http://localhost:3000
    #   默认账号：admin@langfuse.com / password
    #
    # 步骤 4：创建项目并获取 API 密钥
    #   - 登录控制台 → Settings → API Keys
    #   - 创建新的 API Key
    #
    # 步骤 5：配置环境变量
    #   # 在 .env 文件中添加：
    #   LANGFUSE_PUBLIC_KEY=pk-lf-xxxxxxxxxxxxxxxx
    #   LANGFUSE_SECRET_KEY=sk-lf-xxxxxxxxxxxxxxxx
    #   LANGFUSE_HOST=http://localhost:3000  # 自部署地址
    #
    # 步骤 6：数据持久化
    #   # Docker Compose 会自动创建数据卷
    #   # 生产环境建议配置外部数据库：
    #   DATABASE_URL=postgresql://user:pass@db-host:5432/langfuse
    #   CLICKHOUSE_URL=http://clickhouse-host:8123
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # LangChain 集成示例代码
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #
    # from langchain_openai import ChatOpenAI
    # from langfuse.callback import CallbackHandler
    #
    # # 1. 创建 LangFuse 回调处理器
    # langfuse_handler = CallbackHandler(
    #     secret_key="sk-lf-...",
    #     public_key="pk-lf-...",
    #     host="https://cloud.langfuse.com"
    # )
    #
    # # 2. 初始化模型
    # llm = ChatOpenAI(model="gpt-4", temperature=0)
    #
    # # 3. 调用时传入回调
    # response = llm.invoke(
    #     "你好，请介绍一下你自己",
    #     config={"callbacks": [langfuse_handler]}
    # )
    #
    # # 4. 在 LangFuse 控制台查看 Trace
    # #    访问 http://localhost:3000 或 https://cloud.langfuse.com
    # #    可以看到：
    # #    - 完整的调用链
    # #    - 输入/输出内容
    # #    - 耗时统计
    # #    - Token 使用量
    #
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 验证安装是否成功
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #

    try:
        from langfuse import Langfuse

        langfuse_client = Langfuse()

        # 测试追踪（使用正确的 API）
        with langfuse_client.start_as_current_observation(
            name="test-trace", as_type="span", input="测试输入", output="测试输出"
        ) as span:
            trace_id = span.trace_id

        # 在控制台查看是否出现该 Trace
        print(f"\n✓ LangFuse 连接成功！")
        print(f"Trace ID: {trace_id}")
        print("请访问 LangFuse 控制台查看追踪数据")
    except ImportError:
        print("\n⚠ LangFuse 未安装，请运行：pip install langfuse")
    except Exception as e:
        print(f"\n⚠ LangFuse 连接失败：{e}")
        print("请检查环境变量配置：LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_HOST")

if __name__ == "__main__":
    example_6()
