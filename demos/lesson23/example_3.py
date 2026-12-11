"""
Lesson 23 - 示例3：StoreBackend存储后端
源文件: lesson23_deepagents_skills.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import os
from typing import Any
from langchain.chat_models import init_chat_model
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
from langgraph.checkpoint.memory import InMemorySaver
from langchain.tools import tool
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from deepagents.backends.utils import create_file_data
load_dotenv()
langfuse_handler = CallbackHandler()

def example_3():
    from urllib.request import urlopen
    from deepagents import create_deep_agent
    from deepagents.backends import StoreBackend
    from deepagents.backends.utils import create_file_data
    from langgraph.store.memory import InMemoryStore

    store = InMemoryStore()

    skill_url = "https://ghproxy.net/https://raw.githubusercontent.com/langchain-ai/deepagents/refs/heads/main/libs/cli/examples/skills/langgraph-docs/SKILL.md"
    with urlopen(skill_url) as response:
        skill_content = response.read().decode("utf-8")

    print(f"md文件内容:{skill_content}")

    store.put(namespace=("filesystem",), key="/skills/langgraph-docs/SKILL.md", value=create_file_data(skill_content))
    model = init_chat_model("qwen3.6-plus", model_provider="openai", temperature=0.3)

    config = {"callbacks": [langfuse_handler]}
    agent = create_deep_agent(model=model, backend=StoreBackend(store=store), skills=["/skills/"])

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "What is langgraph?",
                }
            ]
        },
        config=config,
    )
    print(f"\n回答:\n{result['messages'][-1].content}")

if __name__ == "__main__":
    example_3()
