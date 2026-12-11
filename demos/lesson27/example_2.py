"""
Lesson 27 - 示例 2：安装与快速启动
源文件: lesson27_final_agent_chat_ui.py (example_2)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

def example_2():
    """
    示例 2：安装与快速启动

    目标：掌握 LangChain UI 的安装和启动方法
    知识点：
      - 方式一：托管版（最快）
      - 方式二：本地开发（脚手架）
      - 方式三：克隆官方仓库
    """
    print("\n===== 示例 2：安装与快速启动 =====")

    print("""
🚀 方式一：托管版（最快，推荐新手）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
直接访问：https://agentchat.vercel.app

无需安装，打开浏览器即可使用。
输入 Agent 部署地址或本地服务地址即可连接。


🚀 方式二：本地开发 - 使用脚手架（推荐）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. 创建项目
npx create-agent-chat-app --project-name my-chat-ui

# 2. 进入项目目录
cd my-chat-ui

# 3. 安装依赖
pnpm install

# 4. 启动开发服务器
pnpm dev

访问 http://localhost:3000 即可使用 UI


🚀 方式三：克隆官方仓库（适合二次开发）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. 克隆仓库
git clone https://github.com/langchain-ai/agent-chat-ui.git

# 2. 进入目录
cd agent-chat-ui

# 3. 安装依赖
pnpm install

# 4. 启动开发服务器
pnpm dev

访问 http://localhost:3000 即可使用 UI


📝 前置要求：
  • Node.js 18+
  • pnpm (推荐) 或 npm/yarn
  • 已部署的 LangChain Agent 服务
    """)

    print("示例 2 演示完成！")
    print("=" * 60)

if __name__ == "__main__":
    example_2()
