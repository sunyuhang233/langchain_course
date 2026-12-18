---
layout: home

hero:
  name: "LangChain 互动学习站"
  text: "27 节实战课程 · 154 个独立 Demo"
  tagline: "将完整课程代码拆分为可单行运行的独立脚本，并配齐概念导读、架构脉络、核心 API 速查、踩坑指南与学习打卡，助你系统构建 AI Agent、RAG、LangGraph 与 Deep Agents 应用。"
  image:
    src: /logo.svg
    alt: LangChain 学习站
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
    - theme: alt
      text: Agent 学习专栏
      link: /agent/01-streamable-http

features:
  - icon: 🧩
    title: 154 个独立可运行 Demo
    details: 原始 lesson01~27.py 完整保留，同时自动拆分到 demos/ 目录，每个示例都可以用一行命令单独运行验证。
  - icon: 🧭
    title: 概念导读与架构脉络
    details: 不再只看裸代码——每课均补充「为什么学 + 执行流程图 + 核心 API 标签 + 常见踩坑」，建立完整工程心智。
  - icon: ✅
    title: 交互式学习进度与自测
    details: 内置本地进度追踪、课后自测清单与微实战挑战，随时记录已学完课时并一键续学下一节。
  - icon: 🔍
    title: 中文全文与 API 检索
    details: 按 ⌘K 即可瞬间搜索任意知识点或 API（如 create_agent、StateGraph、Command、MCP），代码自带行号高亮。
  - icon: 🔁
    title: 文档与源码自动同步
    details: 文档直接引用 demos/ 中的真实 Python 文件，运行 npm run sync 即可自动同步脚本拆分与站点文档。
  - icon: 🚀
    title: 8 大阶段直达生产工程
    details: 覆盖基础调用、RAG、SQL Agent、记忆系统、LangGraph、多代理协作、Deep Agents、Langfuse 监控与 UI 部署。
---

<HomeDashboard />
