---
title: "Lesson 12: LangGraph 高级用法"
description: "掌握子图、时间旅行、中断等高级功能"
outline: [2, 3]
---

# Lesson 12：LangGraph 高级用法

<LessonHeader slug="lesson12" stage="第四阶段：LangGraph 深度掌握" module-code="4.2" difficulty="进阶" duration="约 40 分钟" :demo-count="6" source-file="lesson12_langgraph_advanced.py" prerequisite="L11 LangGraph 基础" prerequisite-link="/lessons/lesson11" :apis="[&quot;Subgraph&quot;, &quot;interrupt&quot;, &quot;Command(resume=...)&quot;, &quot;get_state_history&quot;, &quot;update_state&quot;]" />

## 核心概念导读

本课解锁 LangGraph 最具杀伤力的三大高阶能力：用**子图（Subgraph）**模块化拆解复杂流程；用**时间旅行（Time Travel）**回溯任意历史检查点并分叉重跑；用 **`interrupt()` + `Command(resume)`** 实现生产级人工审批（HITL）。

::: tip 本课学习目标与知识点
**学习目标**：掌握子图、时间旅行、中断等高级功能

**核心知识点**：
- 子图（Subgraphs）
- 时间旅行（Time Travel）
- 中断机制（Interrupts）
- 图嵌套与状态传递
- Checkpointer 机制
- thread_id 与会话管理
- update_state 和状态恢复
:::

## 架构与执行脉络

```text
Node 1 ─▶ Node 2 ─▶ [interrupt() 暂停等待人工审批]
                           │
              用户点击「批准 / 修改参数」
                           ▼
                Command(resume=...) ─▶ 继续执行 Node 3 ─▶ END
```

## 本课 Demo 列表

> 原始完整文件 `lesson12_langgraph_advanced.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：子图 - 图嵌套** | 理解子图的概念和使用 | `python demos/lesson12/example_1.py` |
| 2 | **示例 2：状态快照** | 掌握状态快照 | `python demos/lesson12/example_2.py` |
| 3 | **示例 3：中断机制 - 人工审核** | 掌握 interrupt() 函数实现 Human-in-the-Loop | `python demos/lesson12/example_3.py` |
| 4 | **示例 4：综合实战 - 审批工作流** | 创建完整的审批工作流系统 | `python demos/lesson12/example_4.py` |
| 5 | **示例 5：update_state 恢复执行** | 掌握使用 update_state 修改状态并恢复执行 | `python demos/lesson12/example_5.py` |
| 6 | **示例 6：时间旅行 - 状态回滚** | 掌握使用 update_state 回滚到历史 checkpoint | `python demos/lesson12/example_6.py` |

## 示例 1：子图 - 图嵌套

::: info 示例说明
**目标**：理解子图的概念和使用

**要点**：
- 创建子图
- 子图与主图集成
- 状态隔离与传递
:::

**单独运行此示例**（共 82 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson12/example_1.py
```

<<< @/../demos/lesson12/example_1.py

## 示例 2：状态快照

::: info 示例说明
**目标**：掌握状态快照

**要点**：
- 检查点系统
- 状态历史
:::

**单独运行此示例**（共 132 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson12/example_2.py
```

<<< @/../demos/lesson12/example_2.py

## 示例 3：中断机制 - 人工审核

::: info 示例说明
**目标**：掌握 interrupt() 函数实现 Human-in-the-Loop

**要点**：
- interrupt() 函数（动态中断）
- Command(resume=...) 恢复执行
- 人工审核交互（通过/不通过两种情况）
:::

**单独运行此示例**（共 165 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson12/example_3.py
```

<<< @/../demos/lesson12/example_3.py

## 示例 4：综合实战 - 审批工作流

::: info 示例说明
**目标**：创建完整的审批工作流系统

**要点**：
- 多阶段审批
- 条件分支
- interrupt() 实现人工审核
- Command(resume=...) 恢复执行
:::

**单独运行此示例**（共 223 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson12/example_4.py
```

<<< @/../demos/lesson12/example_4.py

## 示例 5：update_state 恢复执行

::: info 示例说明
**目标**：掌握使用 update_state 修改状态并恢复执行

**要点**：
- update_state 修改 checkpoint 状态
- invoke(None, config) 从暂停点继续
- 状态检查与修正
:::

**单独运行此示例**（共 183 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson12/example_5.py
```

<<< @/../demos/lesson12/example_5.py

## 示例 6：时间旅行 - 状态回滚

::: info 示例说明
**目标**：掌握使用 update_state 回滚到历史 checkpoint

**要点**：
- get_state_history 查看历史状态
- 获取指定 checkpoint 的 ID
- update_state 指定 checkpoint 回滚
- 从回滚点重新执行
:::

**单独运行此示例**（共 137 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson12/example_6.py
```

<<< @/../demos/lesson12/example_6.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 使用 `interrupt()` 时，恢复执行会**重新运行包含 `interrupt()` 的那个节点函数**，因此把有副作用的代码（如扣款、发邮件）放在 `interrupt()` 之后执行！
- 时间旅行和中断恢复都强依赖 Checkpointer，图在 `compile(checkpointer=...)` 时必须传入检查点器。
:::

<LessonChecklist slug="lesson12" :items="[&quot;理解子图如何与父图共享或映射 State 字段&quot;, &quot;掌握 `interrupt()` 暂停与 `Command(resume=...)` 恢复的标准写法&quot;, &quot;能使用 `get_state_history` 查看历史快照并从指定 checkpoint 重新分叉执行&quot;]" challenge="改造 HITL 示例，当人工审批输入 `reject` 时，让图路由到一个“取消并通知用户”的分支节点，而不是直接报错。" />
