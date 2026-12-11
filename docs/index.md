---
layout: home

hero:
  name: "LangChain 系统性学习站"
  text: "27 节课程 · 154 个独立 Demo"
  tagline: "把每节课的多个示例拆分成独立可运行的脚本，配合代码高亮、知识点卡片与全文搜索，专为初学者打造的交互式学习手册。"
  actions:
    - theme: brand
      text: 从 Lesson 01 开始学习
      link: /lessons/lesson01
    - theme: alt
      text: 环境搭建与运行指南
      link: /guide/getting-started
    - theme: alt
      text: 查看完整课程大纲
      link: /guide/curriculum

features:
  - icon: 🧩
    title: 154 个独立可运行 Demo
    details: 原始 lesson01~27.py 完整保留，同时自动拆分到 demos/ 目录，每个示例都可以用一行命令单独运行。
  - icon: 📚
    title: 8 大阶段循序渐进
    details: 从基础模型调用、工具与提示词，到 RAG、SQL Agent、记忆系统、LangGraph、多代理与 Deep Agents。
  - icon: 🔍
    title: 全文搜索与行号高亮
    details: 内置中文全文搜索，随时检索 API 名称（如 create_agent、StateGraph、Command），代码自带行号与一键复制。
  - icon: 🔁
    title: 文档与源码自动同步
    details: 文档通过 VitePress 直接引用 demos/ 中的真实 Python 文件，修改脚本后网站展示自动保持一致。
  - icon: 📺
    title: 配套 B 站视频教程
    details: 结合 Bilibili 课程视频边看边敲代码，右侧大纲一键定位到本课的任意一个示例。
  - icon: 🚀
    title: GitHub Pages 自动部署
    details: 内置 GitHub Actions 工作流，每次推送代码自动构建发布，随时随地打开浏览器复习。
---

## 🗺️ 学习路线总览

| 阶段 | 课程范围 | 核心主题 | 入口 |
| :--- | :--- | :--- | :--- |
| **第一阶段：基础入门** | Lesson 01 - 04 | 环境搭建、模型与消息、工具高级用法、提示词与中间件 | [进入第一阶段 →](/lessons/lesson01) |
| **第二阶段：核心应用** | Lesson 05 - 08 | Agent 基础、RAG 系统构建、SQL Agent、上下文工程 | [进入第二阶段 →](/lessons/lesson05) |
| **第三阶段：记忆系统** | Lesson 09 - 10 | 短期记忆（Thread 级）、长期记忆（跨会话 Store） | [进入第三阶段 →](/lessons/lesson09) |
| **第四阶段：LangGraph** | Lesson 11 - 14 | StateGraph、子图、时间旅行、HITL 中断、流式与实战 | [进入第四阶段 →](/lessons/lesson11) |
| **第五阶段：多代理系统** | Lesson 15 - 19 | Subagents、Handoffs 交接、Router 路由、工具与工作流 | [进入第五阶段 →](/lessons/lesson15) |
| **第六阶段：Deep Agents** | Lesson 20 - 25 | create_deep_agent、Backend 后端、Skills 技能、ACP/MCP | [进入第六阶段 →](/lessons/lesson20) |
| **第七阶段：观测与测试** | Lesson 26 | Langfuse 回调追踪、Token 监控与评估 | [进入第七阶段 →](/lessons/lesson26) |
| **第八阶段：部署与 UI** | Lesson 27 | Agent Chat UI 与生产部署 | [进入第八阶段 →](/lessons/lesson27) |
