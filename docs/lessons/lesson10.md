---
title: "Lesson 10: 长期记忆"
description: "掌握跨会话的长期记忆实现"
outline: [2, 3]
---

# Lesson 10：长期记忆

<LessonHeader slug="lesson10" stage="第三阶段：记忆系统" module-code="3.2" difficulty="进阶" duration="约 35 分钟" :demo-count="5" source-file="lesson10_long_term_memory.py" prerequisite="L09 短期记忆" prerequisite-link="/lessons/lesson09" :apis="[&quot;InMemoryStore&quot;, &quot;namespace&quot;, &quot;put&quot;, &quot;search&quot;, &quot;Semantic Memory&quot;]" />

## 核心概念导读

短期记忆只在单次会话有效，而长期记忆能让 Agent 跨天、跨会话记住用户的偏好、身份与历史经验。本课基于 LangGraph Store，深入讲解语义记忆、情景记忆、程序性记忆以及 Profile（单一画像）vs Collection（集合条目）两种建模方式。

::: tip 本课学习目标与知识点
**学习目标**：掌握跨会话的长期记忆实现

**核心知识点**：
- 持久化存储
- 用户画像构建
- 记忆检索与更新
- Profile vs Collection 模式
:::

## 架构与执行脉络

```text
会话 A：用户说“我喜欢用 Python 且偏好简洁回复”
      │  提取长期记忆并写入 Store(namespace=(user_id, 'memories'))
      ▼
会话 B（全新 thread_id）：检索 Store 注入上下文 ─▶ 个性化回答
```

## 本课 Demo 列表

> 原始完整文件 `lesson10_long_term_memory.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：基础长期记忆 - 用户信息存储** | 理解长期记忆的基本概念 | `python demos/lesson10/example_1.py` |
| 2 | **示例 2：Checkpointer + Store 组合使用** | 展示短期记忆与长期记忆如何配合 | `python demos/lesson10/example_2.py` |
| 3 | **示例 3：记忆检索与搜索** | 掌握长期记忆的检索能力 | `python demos/lesson10/example_3.py` |
| 4 | **示例 4：Profile vs Collection 模式** | 理解两种存储模式的区别 | `python demos/lesson10/example_4.py` |
| 5 | **示例 5：综合实战 - 个人学习助手** | 创建带长期记忆的学习助手 | `python demos/lesson10/example_5.py` |

## 示例 1：基础长期记忆 - 用户信息存储

::: info 示例说明
**目标**：理解长期记忆的基本概念

**要点**：
- Store 的持久化
- 跨会话数据保留
- 用户信息管理
:::

**单独运行此示例**（共 122 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson10/example_1.py
```

<<< @/../demos/lesson10/example_1.py

## 示例 2：Checkpointer + Store 组合使用

::: info 示例说明
**目标**：展示短期记忆与长期记忆如何配合

**要点**：
- Checkpointer 维持当前对话流（短期）
- Store 保存用户长期画像（长期）
- 两者同时传入 create_agent
:::

**单独运行此示例**（共 157 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson10/example_2.py
```

<<< @/../demos/lesson10/example_2.py

## 示例 3：记忆检索与搜索

::: info 示例说明
**目标**：掌握长期记忆的检索能力

**要点**：
- 全文搜索
- 按条件过滤
- 相关性排序
:::

**单独运行此示例**（共 155 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson10/example_3.py
```

<<< @/../demos/lesson10/example_3.py

## 示例 4：Profile vs Collection 模式

::: info 示例说明
**目标**：理解两种存储模式的区别

**要点**：
- Profile：单用户单一档案
- Collection：多条目集合
:::

**单独运行此示例**（共 133 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson10/example_4.py
```

<<< @/../demos/lesson10/example_4.py

## 示例 5：综合实战 - 个人学习助手

::: info 示例说明
**目标**：创建带长期记忆的学习助手

**要点**：
- 学习进度追踪
- 知识点掌握情况
- 个性化推荐
- 完整实现
:::

**单独运行此示例**（共 161 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson10/example_5.py
```

<<< @/../demos/lesson10/example_5.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- `namespace` 设计要有清晰层级（如 `(tenant_id, user_id, 'profile')`），避免不同用户的长期记忆混在一起造成隐私泄露。
- 热路径（同步）写记忆会增加响应延迟，生产环境对非实时记忆建议放到后台异步更新。
:::

<LessonChecklist slug="lesson10" :items="[&quot;理解短期记忆（Checkpointer）与长期记忆（Store）的本质区别&quot;, &quot;掌握 `store.put()`、`store.get()` 和 `store.search()` 的命名空间用法&quot;, &quot;能区分 Profile（结构化画像）和 Collection（事实清单）两种记忆存储策略&quot;]" challenge="模拟开启两个完全不同的 `thread_id`，在第一个会话告诉 Agent 你的职业和偏好，在第二个会话验证它是否主动记住并应用。" />
