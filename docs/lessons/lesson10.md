---
title: "Lesson 10: 长期记忆"
description: "掌握跨会话的长期记忆实现"
outline: [2, 3]
---

# Lesson 10：长期记忆

<Badge type="tip" text="第三阶段：记忆系统" /> <Badge type="info" text="模块 3.2" /> <Badge type="info" text="共 5 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握跨会话的长期记忆实现

**核心知识点**：
- 持久化存储
- 用户画像构建
- 记忆检索与更新
- Profile vs Collection 模式
:::

> 原始完整文件：`lesson10_long_term_memory.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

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
