---
title: 快速开始与环境配置
description: 如何在本地配置 Python 环境并单独运行拆分后的每个 LangChain Demo
---

# 快速开始与环境配置

欢迎来到 LangChain 学习站！本仓库已经将原本庞大的 `lesson01~27.py` 拆分成 **154 个独立可运行的 Demo 文件**，方便你作为初学者逐个运行、逐行理解。

## 1. 克隆仓库并创建 Python 虚拟环境

建议使用 **Python 3.12+**（部分课程使用了新版 f-string 等语法）：

```bash
git clone https://github.com/sunyuhang233/langchain_course.git
cd langchain_course

# 创建并激活虚拟环境
python3 -m venv .venv
source .venv/bin/activate  # macOS / Linux
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
```

## 2. 安装 Python 依赖

```bash
pip install -U langchain langchain-openai langgraph python-dotenv langfuse
```

::: tip 按需安装扩展依赖
后续课程（如 RAG、SQL Agent、Deep Agents、MCP）可能会用到额外包（例如 `langchain-community`、`chromadb`、`deepagents` 等），在运行对应示例时若提示缺少某个包，直接 `pip install <包名>` 即可。
:::

## 3. 配置 `.env` 环境变量

在仓库根目录创建 `.env` 文件：

```bash
OPENAI_API_KEY=你的API_Key
OPENAI_API_BASE=https://ark.cn-beijing.volces.com/api/coding/v3

# 可选：Langfuse 监控（不配置也不影响 Agent 正常运行）
# LANGFUSE_PUBLIC_KEY=pk-lf-xxx
# LANGFUSE_SECRET_KEY=sk-lf-xxx
# LANGFUSE_BASE_URL=http://localhost:3000
```

## 4. 单独运行任意一个 Demo

现在你不需要打开几百行的完整文件去手动注释/取消注释 `main()` 了！直接在仓库根目录运行拆分好的文件：

```bash
# 运行第 1 课的第 1 个示例（Hello World Agent）
python demos/lesson01/example_1.py

# 运行第 1 课的第 2 个示例（带天气工具的 Agent）
python demos/lesson01/example_2.py
```

原始文件（如 `lesson01_environment_and_quickstart.py`）也完整保留在仓库根目录，方便对照 B 站视频源码。

## 5. 本地预览与更新本学习网站

如果你想在本地启动这个 VitePress 学习网站：

```bash
# 安装前端依赖（只需执行一次，需要 Node.js 18+）
npm install

# 启动本地开发服务器
npm run docs:dev
```

如果你以后修改了根目录下的 `lessonXX_*.py` 或新增了课程，运行下面一条命令即可重新拆分 `demos/` 并更新 `docs/`：

```bash
npm run sync
```
