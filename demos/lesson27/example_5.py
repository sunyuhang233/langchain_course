"""
Lesson 27 - 示例 5：自定义界面与高级功能
源文件: lesson27_final_agent_chat_ui.py (example_5)
"""

import sys
from pathlib import Path

# 确保可以导入仓库根目录下的辅助模块
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

def example_5():
    """
    示例 5：自定义界面与高级功能

    目标：学习如何自定义 UI 和使用高级功能
    知识点：
      - 隐藏特定消息类型
      - 自定义消息显示逻辑
      - 生成式 UI
      - 部署到生产环境
    """
    print("\n===== 示例 5：自定义界面与高级功能 =====")

    print("""
🎨 自定义界面：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1️⃣ 隐藏特定消息类型
──────────────────────────────────────
编辑前端代码，修改消息渲染逻辑：

// 在 components/chat-message.tsx 中
const shouldHideMessage = (message: Message) => {
  // 隐藏工具调用的中间结果
  if (message.type === 'tool_result' && message.hidden) {
    return true;
  }
  return false;
};


2️⃣ 自定义消息样式
──────────────────────────────────────
修改主题和样式：

// 在 app/globals.css 中
:root {
  --primary-color: #4F46E5;
  --bg-color: #F9FAFB;
  --message-bg: #FFFFFF;
}

// 自定义工具调用卡片
.tool-call-card {
  border-left: 3px solid var(--primary-color);
  padding: 12px;
  background: #F3F4F6;
}


3️⃣ 生成式 UI (Generative UI)
──────────────────────────────────────
让 Agent 动态生成 UI 组件：

# 在 Agent 中返回结构化数据
from langchain_core.messages import ToolMessage

def my_tool(query: str) -> str:
    result = fetch_data(query)
    # 返回可渲染的 JSON 格式
    return json.dumps({
        "type": "chart",
        "data": result,
        "config": {"type": "bar", "title": "销售数据"}
    })

UI 会根据返回类型自动渲染对应组件


🚀 部署到生产环境：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

方式 1：Vercel（推荐，最简单）
──────────────────────────────────────
# 1. 将代码推送到 GitHub
git push

# 2. 在 Vercel 导入项目
# 3. 设置环境变量
VERCEL_ENV=production
NEXT_PUBLIC_AGENT_URL=https://your-agent-api.com

# 4. 部署
vercel --prod


方式 2：Docker 部署
──────────────────────────────────────
# Dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]

# 构建和运行
docker build -t agent-chat-ui .
docker run -p 3000:3000 agent-chat-ui


方式 3：自托管 (Node.js)
──────────────────────────────────────
# 构建
npm run build

# 启动生产服务器
npm start

# 或使用 PM2 管理进程
pm2 start npm --name "agent-chat" -- start


📚 进阶资源：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  • 官方文档：https://docs.langchain.com/oss/python/langchain/ui
  • GitHub 仓库：https://github.com/langchain-ai/agent-chat-ui
  • 在线演示：https://agentchat.vercel.app
  • 自定义指南：参考仓库中的 Hiding Messages in the Chat 文档
    """)

    print("示例 5 演示完成！")
    print("=" * 60)

if __name__ == "__main__":
    example_5()
