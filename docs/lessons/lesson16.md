---
title: "Lesson 16: 代理交接 (Handoffs)"
description: "掌握多代理之间的交接与协作机制"
outline: [2, 3]
---

# Lesson 16：代理交接 (Handoffs)

<LessonHeader slug="lesson16" stage="第五阶段：多代理系统" module-code="5.2" difficulty="架构" duration="约 45 分钟" :demo-count="8" source-file="lesson16_multi_agent_handoffs.py" prerequisite="L15 多代理基础" prerequisite-link="/lessons/lesson15" :apis="[&quot;Command(goto=...)&quot;, &quot;Handoffs&quot;, &quot;State Transition&quot;, &quot;Multi-stage Support&quot;]" />

## 核心概念导读

不同于 Supervisor 居中调度，**Handoffs（代理交接）** 让当前代理在识别到场景切换时，直接把控制权和上下文移交给下一个专职代理（例如：售前咨询 -> 技术排查 -> 退款专员），非常适合多阶段客服和状态机式业务流程。

::: tip 本课学习目标与知识点
**学习目标**：掌握多代理之间的交接与协作机制

**核心知识点**：
- 代理交接的概念与架构
- 客户支持工作流中的多级交接
- 代理状态转换与传递
- 多阶段处理流程设计
- 电商客服系统实战
- Command 对象与 ToolMessage 配对（补充）
:::

## 架构与执行脉络

```text
用户 ─▶ [分诊代理] ──(Command.goto)──▶ [订单专员]
             ▲                             │
             └────(需要升级技术支持)────────▶ [技术专家]
```

## 本课 Demo 列表

> 原始完整文件 `lesson16_multi_agent_handoffs.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：基础代理交接（客服转技术）** | 理解代理交接的基本概念 | `python demos/lesson16/example_1.py` |
| 2 | **示例 2：客户支持工作流（多级支持）** | 实现三级客户支持体系 | `python demos/lesson16/example_2.py` |
| 3 | **示例 3：代理状态转换** | 掌握代理之间的状态传递 | `python demos/lesson16/example_3.py` |
| 4 | **示例 4：多阶段处理流程 - 三种分类方式对比-结构化输出** | 对比三种实现强制分类的方法 | `python demos/lesson16/example_4.py` |
| 5 | **示例 5：手动交接模式 - 共享状态的电商客服系统** | 理解手动交接与共享状态的机制 | `python demos/lesson16/example_5.py` |
| 6 | **示例 6：自动交接 - 方式1：Command(goto) 直接跳转** | 使用 Command 的 goto 参数实现真正的自动交接 | `python demos/lesson16/example_6.py` |
| 7 | **示例 7：自动交接 - 方式2：条件边路由** | 使用条件边函数实现自动交接 | `python demos/lesson16/example_7.py` |
| 8 | **示例 8：自动交接 - 方式3：Supervisor 模式** | 使用 Supervisor 统一调度子代理 | `python demos/lesson16/example_8.py` |

## 示例 1：基础代理交接（客服转技术）

::: info 示例说明
**目标**：理解代理交接的基本概念

**要点**：
- 客服代理与技术代理的职责分离
- 交接条件的判断逻辑
- 交接时的上下文传递
:::

**单独运行此示例**（共 118 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson16/example_1.py
```

<<< @/../demos/lesson16/example_1.py

## 示例 2：客户支持工作流（多级支持）

::: info 示例说明
**目标**：实现三级客户支持体系

**要点**：
- 一级支持：基础问题（FAQ）
- 二级支持：复杂问题（订单异常）
- 三级支持：专家支持（投诉处理）
- 逐级升级机制
:::

**单独运行此示例**（共 169 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson16/example_2.py
```

<<< @/../demos/lesson16/example_2.py

## 示例 3：代理状态转换

::: info 示例说明
**目标**：掌握代理之间的状态传递

**要点**：
- 状态上下文构建
- 交接记录追踪
- 多代理共享状态
:::

**单独运行此示例**（共 120 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson16/example_3.py
```

<<< @/../demos/lesson16/example_3.py

## 示例 4：多阶段处理流程 - 三种分类方式对比-结构化输出

::: info 示例说明
**目标**：对比三种实现强制分类的方法

**要点**：
- 方式 1：关键词匹配（无结构化约束）
- 方式 2：response_format 参数（create_agent 原生支持）
- 方式 3：with_structured_output（模型层约束）
- Checkpointer 状态记忆
:::

**单独运行此示例**（共 225 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson16/example_4.py
```

<<< @/../demos/lesson16/example_4.py

## 示例 5：手动交接模式 - 共享状态的电商客服系统

::: info 示例说明
**目标**：理解手动交接与共享状态的机制

**要点**：
- 手动交接：外部代码控制代理切换（非自动）
- 共享状态：通过 checkpointer 跨代理共享 State
- State 持久化：state_schema vs context_schema 的区别
- Command 的作用：更新状态，但不会自动跳转代理
- 方式1：Command(goto="agent_name") 跳转到指定节点
- 方式2：构建多节点图，使用条件路由
- 方式3：Supervisor 模式统一调度
:::

**单独运行此示例**（共 523 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson16/example_5.py
```

<<< @/../demos/lesson16/example_5.py

## 示例 6：自动交接 - 方式1：Command(goto) 直接跳转

::: info 示例说明
**目标**：使用 Command 的 goto 参数实现真正的自动交接

**要点**：
- Command(goto="agent_name") 跳转到指定代理
- 构建多节点图，将所有代理放入同一个图
- 工具返回 Command 控制流程跳转
:::

**单独运行此示例**（共 188 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson16/example_6.py
```

<<< @/../demos/lesson16/example_6.py

## 示例 7：自动交接 - 方式2：条件边路由

::: info 示例说明
**目标**：使用条件边函数实现自动交接

**要点**：
- 工具更新 State 字段
- 条件边函数根据 State 决定路由
- 灵活的多分支路由
:::

**单独运行此示例**（共 226 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson16/example_7.py
```

<<< @/../demos/lesson16/example_7.py

## 示例 8：自动交接 - 方式3：Supervisor 模式

::: info 示例说明
**目标**：使用 Supervisor 统一调度子代理

**要点**：
- Supervisor 作为中心控制器
- 子代理专注特定任务
- Supervisor 决定调用哪个子代理
:::

**单独运行此示例**（共 186 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson16/example_8.py
```

<<< @/../demos/lesson16/example_8.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 交接时要通过 `Command(goto=..., update=...)` 同步更新当前活跃代理标记，否则下一轮用户输入还会回到旧代理。
- 务必为每个代理声明合法的交接目标，避免两个代理互相 `goto` 形成乒乓死循环。
:::

<LessonChecklist slug="lesson16" :items="[&quot;能对比 Supervisor（集中调度）与 Handoffs（去中心化交接）的适用场景&quot;, &quot;掌握使用 `Command` 同时完成状态更新与控制权跳转&quot;, &quot;理解多阶段客服系统中如何保持对话历史在交接后平滑延续&quot;]" challenge="在客服交接流程中增加一个“满意度回访节点”，当订单或技术专员解决完问题后自动交接给回访代理。" />
