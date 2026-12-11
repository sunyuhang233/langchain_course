"""
Lesson 27 - 示例 3：配置与连接 Agent
源文件: lesson27_final_agent_chat_ui.py (example_3)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

def example_3():
    """
    示例 3：配置与连接 Agent

    目标：学会如何配置 UI 以连接自己的 Agent
    知识点：
      - Graph ID 配置
      - Deployment URL 配置
      - LangSmith API Key（可选）
      - 自动行为与验证
    """
    print("\n===== 示例 3：配置与连接 Agent =====")

    print("""
🔧 配置步骤：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

启动 UI 后，在界面配置面板中填写以下参数：

1️⃣ Graph ID（图 ID）
──────────────────────────────────────
输入你的 Agent 图名称。

获取方式：查看 langgraph.json 文件中的 graphs 字段

示例 langgraph.json：
{
  "graphs": {
    "my_agent": "./agent.py:build_agent"
  }
}

则 Graph ID 为：my_agent


2️⃣ Deployment URL（部署 URL）
──────────────────────────────────────
输入 Agent 服务端点地址。

本地开发：http://localhost:2024
生产环境：https://your-domain.com/api

注意：确保 Agent 服务已启动并可访问


3️⃣ LangSmith API Key（可选）
──────────────────────────────────────
如果不是本地部署，需要填写 API Key 用于鉴权。

获取方式：
1. 访问 https://smith.langchain.com
2. 登录账户
3. 在 Settings > API Keys 中创建


✅ 配置完成后：
  • UI 会自动拉取 Agent 的中断线程
  • 显示可用的对话线程列表
  • 可以直接开始对话


📋 配置示例：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Graph ID:          my_customer_agent
Deployment URL:    http://localhost:2024
LangSmith API Key: lsv2_pt_xxxxxxxxxxxx (可选)


🔌 除了 langgraph-cli，还有哪些方式可以创建 Agent 服务地址？
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

除了使用 langgraph-cli (langgraph dev/up)，还有以下几种方式：


方式 1：使用 FastAPI 直接部署（推荐，灵活）
──────────────────────────────────────
# agent_server.py
from fastapi import FastAPI
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.api import create_langgraph_server

@tool
def search_database(query: str) -> str:
    '搜索数据库'
    return f"搜索结果: {query}"

# 创建 Agent
agent = create_agent(
    model="gpt-4",
    tools=[search_database],
    system_prompt="你是一个数据库查询助手"
)

# 创建 LangGraph 服务器
app = create_langgraph_server(
    agent,
    path="/invoke",
    config={"configurable": {"thread_id": "default"}}
)

# 启动服务
# uvicorn agent_server:app --host 0.0.0.0 --port 2024

# UI 配置：
# Deployment URL: http://localhost:2024
# Graph ID: agent (或你在 create_langgraph_server 中指定的名称)


方式 2：使用 Flask 部署（轻量级）
──────────────────────────────────────
# flask_agent.py
from flask import Flask, request, jsonify
from langchain.agents import create_agent

app = Flask(__name__)

agent = create_agent(
    model="gpt-4",
    tools=[],
    system_prompt="你是一个助手"
)

@app.route("/invoke", methods=["POST"])
def invoke_agent():
    data = request.json
    messages = data.get("messages", [])
    result = agent.invoke({"messages": messages})
    return jsonify({"messages": result["messages"]})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=2024)

# 启动：python flask_agent.py
# UI 配置：http://localhost:2024


方式 3：使用 LangGraph Platform Cloud（托管，最简单）
──────────────────────────────────────
# 无需本地部署，直接使用 LangChain 官方托管服务

1. 在 LangSmith 中创建 Deployment
2. 上传你的 agent.py 和 langgraph.json
3. 获取云端 URL

# UI 配置：
# Deployment URL: https://api.langchain.com/v1/deployments/your-deployment-id
# Graph ID: your_agent_name
# LangSmith API Key: 必填


方式 4：使用 Docker 自定义部署（完整实战）
──────────────────────────────────────
📁 项目结构
my-agent/
├── agent_server.py      # FastAPI 服务代码
├── requirements.txt     # Python 依赖
├── .env                 # 环境变量（API Key 等）
├── Dockerfile           # 镜像构建文件
└── docker-compose.yml   # (推荐) 一键编排


📝 步骤 1：创建 agent_server.py
──────────────────────────────────────
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv

load_dotenv()
app = FastAPI(title="LangChain Agent Server")

@tool
def search_db(query: str) -> str:
    '模拟数据库搜索'
    return f"搜索结果: {query}"

model = init_chat_model("gpt-4", model_provider="openai")
agent = create_react_agent(model, [search_db])

class ChatRequest(BaseModel):
    messages: list[dict]

@app.post("/invoke")
async def invoke(req: ChatRequest):
    try:
        result = agent.invoke({"messages": req.messages})
        return {"messages": result["messages"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


📝 步骤 2：创建 requirements.txt
──────────────────────────────────────
fastapi==0.155.0
uvicorn==0.34.0
langchain==0.3.0
langchain-openai==0.3.0
langgraph==0.2.0
python-dotenv==1.0.0
pydantic==2.10.0


📝 步骤 3：创建 .env
──────────────────────────────────────
OPENAI_API_KEY=sk-xxxxx
OPENAI_BASE_URL=https://api.openai.com  # 兼容接口可替换


📝 步骤 4：创建 Dockerfile
──────────────────────────────────────
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 2024
CMD ["uvicorn", "agent_server:app", "--host", "0.0.0.0", "--port", "2024"]


📝 步骤 5：创建 docker-compose.yml (强烈推荐)
──────────────────────────────────────
version: '3.8'
services:
  agent-server:
    build: .
    ports:
      - "2024:2024"
    env_file:
      - .env
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:2024/docs"]
      interval: 30s
      timeout: 10s
      retries: 3


🐳 步骤 6：构建与运行
──────────────────────────────────────
# 方式 A：使用 docker-compose (推荐，一行命令)
docker-compose up -d --build

# 方式 B：手动构建运行
docker build -t my-agent-server .
docker run -d --name agent -p 2024:2024 --env-file .env my-agent-server


🧪 步骤 7：验证服务
──────────────────────────────────────
# 查看运行日志
docker logs -f agent

# 访问 Swagger 自动文档
open http://localhost:2024/docs

# 手动调用测试
curl -X POST http://localhost:2024/invoke \\
  -H "Content-Type: application/json" \\
  -d '{"messages": [{"role": "user", "content": "你好"}]}'


🔗 UI 配置
──────────────────────────────────────
Deployment URL: http://localhost:2024
Graph ID: agent (或留空，取决于 UI 版本)


方式 5：使用 Serverless 部署（AWS Lambda / Vercel Functions）
──────────────────────────────────────
# vercel_function/api/agent.py
from langchain.agents import create_agent
import json

agent = create_agent(model="gpt-4", tools=[])

def handler(event, context):
    body = json.loads(event["body"])
    messages = body.get("messages", [])
    result = agent.invoke({"messages": messages})

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"messages": result["messages"]})
    }

# UI 配置：
# Deployment URL: https://your-project.vercel.app/api/agent


📊 方式对比：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
方式              | 难度 | 灵活性 | 适用场景
──────────────────┼──────┼────────┼────────────────
langgraph-cli     | ⭐   | ⭐⭐⭐   | 本地开发、快速原型
FastAPI           | ⭐⭐  | ⭐⭐⭐⭐⭐| 生产环境、自定义需求
Flask             | ⭐⭐  | ⭐⭐⭐   | 简单项目、轻量级
LangGraph Cloud   | ⭐   | ⭐⭐    | 快速上线、不想运维
Docker            | ⭐⭐⭐ | ⭐⭐⭐⭐ | 容器化部署、微服务
Serverless        | ⭐⭐⭐ | ⭐⭐⭐   | 弹性伸缩、按需付费
    """)

    print("示例 3 演示完成！")
    print("=" * 60)

if __name__ == "__main__":
    example_3()
