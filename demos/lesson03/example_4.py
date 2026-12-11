"""
Lesson 03 - 示例 4：工具错误处理
源文件: lesson03_tools_advanced.py (example_4)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import warnings
import logging
warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
warnings.filterwarnings("ignore", message=".*Pydantic serializer.*")
warnings.filterwarnings("ignore", message=".*Pre-structured output.*")
logging.getLogger("pydantic").setLevel(logging.ERROR)
from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from pydantic import BaseModel, Field
from typing import Literal
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
langfuse_handler = CallbackHandler()

def example_4():
    """
    示例 4：工具错误处理

    目标：掌握工具错误处理的最佳实践
    知识点：
      - 工具内部异常处理
      - 返回错误信息给 AI
      - 使用 ToolMessage 处理错误
    """
    print("\n===== 示例 4：工具错误处理 =====")

    # 工具 1：带错误处理的 API 调用
    @tool
    def call_api(endpoint: str, params: str = "") -> str:
        """
        调用外部 API 获取数据。

        参数:
            endpoint: API 端点名称
            params: 查询参数

        返回:
            API 响应数据
        """
        # 模拟 API 调用
        api_db = {
            "users": '{"id": 1, "name": "张三", "email": "zhangsan@example.com"}',
            "products": '{"id": 101, "name": "iPhone", "price": 5999}',
        }

        try:
            if endpoint not in api_db:
                raise ValueError(f"未知的 API 端点: {endpoint}")

            # 模拟网络错误
            if endpoint == "error":
                raise ConnectionError("网络连接失败")

            return api_db[endpoint]

        except ValueError as e:
            # 参数错误 - 返回清晰的错误信息
            return f"参数错误: {e}"

        except ConnectionError as e:
            # 网络错误 - 返回可恢复的错误
            return f"网络错误: {e}，请稍后重试"

        except Exception as e:
            # 其他错误
            return f"未知错误: {type(e).__name__} - {e}"

    # 工具 2：带重试逻辑的工具
    @tool
    def fetch_data_with_retry(url: str, max_retries: int = 3) -> str:
        """
        从 URL 获取数据，支持自动重试。

        参数:
            url: 目标 URL
            max_retries: 最大重试次数，默认 3 次

        返回:
            获取的数据
        """
        import random

        # 模拟不稳定的网络连接
        for attempt in range(1, max_retries + 1):
            try:
                # 模拟 50% 的失败率
                if random.random() < 0.5 and attempt < max_retries:
                    raise ConnectionError(f"第 {attempt} 次尝试失败")

                # 模拟成功响应
                return f"成功获取数据（尝试次数: {attempt}）\n内容: {{'status': 'ok', 'data': '示例数据'}}"

            except ConnectionError as e:
                if attempt == max_retries:
                    return f"错误: 达到最大重试次数 ({max_retries})，最后错误: {e}"
                # 继续重试
                continue

        return "错误: 未知失败"

    # 初始化模型
    model = init_chat_model("doubao-seed-2.0-lite", model_provider="openai", temperature=0.3)

    # 创建 Agent
    agent = create_agent(
        model=model,
        tools=[call_api, fetch_data_with_retry],
        system_prompt="""你是一个技术助手，可以调用 API 和获取数据。
如果遇到错误，请向用户解释并建议解决方案。""",
    )

    # 测试 1：正常调用
    print("\n--- 测试 1：正常 API 调用 ---")
    result1 = agent.invoke({"messages": [("user", "帮我调用 users API")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result1['messages'][-1].content}")

    # 测试 2：错误处理
    print("\n--- 测试 2：错误处理 ---")
    result2 = agent.invoke({"messages": [("user", "帮我调用 error API")]}, config={"callbacks": [langfuse_handler]})
    print(f"AI: {result2['messages'][-1].content}")

if __name__ == "__main__":
    example_4()
