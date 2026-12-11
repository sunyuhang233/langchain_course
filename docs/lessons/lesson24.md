---
title: "Lesson 24: 记忆与权限控制"
description: "掌握 Deep Agents 的记忆系统、权限控制和人类介入机制，构建生产级 Agent"
outline: [2, 3]
---

# Lesson 24：记忆与权限控制

<LessonHeader slug="lesson24" stage="第六阶段：Deep Agents 框架" module-code="6.5" difficulty="架构" duration="约 40 分钟" :demo-count="6" source-file="lesson24_deepagents_memory.py" prerequisite="L23 技能系统 (Skills)" prerequisite-link="/lessons/lesson23" :apis="[&quot;memory&quot;, &quot;AGENTS.md&quot;, &quot;interrupt_on&quot;, &quot;permissions&quot;, &quot;HITL&quot;]" />

## 核心概念导读

给 Deep Agent 赋予读写文件和执行命令的能力后，**记忆持久化**与**安全权限护栏**就成了上线前的必修课。本课详解 `memory` 长期指令文件加载、细粒度 `permissions` 权限控制，以及对高危工具配置 `interrupt_on` 强制人工确认。

::: tip 本课学习目标与知识点
**学习目标**：掌握 Deep Agents 的记忆系统、权限控制和人类介入机制，构建生产级 Agent

**核心知识点**：
- FilesystemPermission 文件系统权限控制
- memory 参数自动记忆
- 短期记忆 vs 长期记忆
- 记忆文件格式和管理
- memory vs backend 对比
- interrupt_on 人类介入机制
- 综合实战：生产级 Agent 系统
:::

## 架构与执行脉络

```text
Agent 发起敏感操作 (write_file / delete / execute)
               │
               ▼
     [permissions 策略检查] ──(拒绝)──▶ 拦截并返回无权限
               │ (需审批: interrupt_on)
               ▼
       暂停等待人工批准 ─▶ 允许后放行执行
```

## 本课 Demo 列表

> 原始完整文件 `lesson24_deepagents_memory.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：FilesystemPermission 文件系统权限控制** | 掌握声明式文件系统权限配置 | `python demos/lesson24/example_1.py` |
| 2 | **示例 2：memory 参数注入上下文** | 掌握 memory 参数的用法，实现自动上下文注入 | `python demos/lesson24/example_2.py` |
| 3 | **示例 3：interrupt_on 人类介入机制** | 掌握 HITL 配置和中断处理流程 | `python demos/lesson24/example_3.py` |
| 4 | **示例 4：综合实战 - 融合 FilesystemPermission + Memory + HITL** | 将前 3 个示例的核心能力整合，构建一个可落地的生产级 Agent | `python demos/lesson24/example_4.py` |
| 5 | **示例 5：终极综合实战 - 融合 Lesson 20-24 所有知识点 + OpenSandbox** | 构建一个生产级 AI 研究助手，综合运用 Deep Agents 全部核心能力 | `python demos/lesson24/example_5.py` |
| 6 | **示例 6：真实编程场景架构 - 安全网与语义化工具** | 模拟工业级 AI 编程助手（如 Devin, Copilot Workspace）的设计模式 | `python demos/lesson24/example_6.py` |

## 示例 1：FilesystemPermission 文件系统权限控制

::: info 示例说明
**目标**：掌握声明式文件系统权限配置

**要点**：
- FilesystemPermission 核心字段（operations, paths, mode）
- 首次匹配优先原则
- 隔离工作区目录
- 保护敏感文件
- 子代理权限继承与覆盖
:::

**单独运行此示例**（共 327 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson24/example_1.py
```

<<< @/../demos/lesson24/example_1.py

## 示例 2：memory 参数注入上下文

::: info 示例说明
**目标**：掌握 memory 参数的用法，实现自动上下文注入

**要点**：
- memory 参数自动加载文件内容到 system_prompt
- memory vs backend 的区别
- StateBackend 下的 memory 用法
- StoreBackend 下的 memory 用法
:::

**单独运行此示例**（共 228 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson24/example_2.py
```

<<< @/../demos/lesson24/example_2.py

## 示例 3：interrupt_on 人类介入机制

::: info 示例说明
**目标**：掌握 HITL 配置和中断处理流程

**要点**：
- interrupt_on 字典配置
- 三种决策类型：approve / edit / reject
- 中断处理流程
- 多工具调用批量中断
- Checkpointer 是必需的
:::

**单独运行此示例**（共 287 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson24/example_3.py
```

<<< @/../demos/lesson24/example_3.py

## 示例 4：综合实战 - 融合 FilesystemPermission + Memory + HITL

::: info 示例说明
**目标**：将前 3 个示例的核心能力整合，构建一个可落地的生产级 Agent

**要点**：
- 示例 1：FilesystemPermission 声明式权限控制（隔离工作区、保护敏感文件）
- 示例 2：memory 参数自动注入 + CompositeBackend 路由（短期 StateBackend + 长期 StoreBackend）
- 示例 3：interrupt_on 人类介入 + checkpointer 状态持久化 + subagents 任务委托
- 架构设计：多组件协同工作流
:::

**单独运行此示例**（共 319 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson24/example_4.py
```

<<< @/../demos/lesson24/example_4.py

## 示例 5：终极综合实战 - 融合 Lesson 20-24 所有知识点 + OpenSandbox

::: info 示例说明
**目标**：构建一个生产级 AI 研究助手，综合运用 Deep Agents 全部核心能力

**要点**：
- create_deep_agent 基础用法
- 内置工具：文件系统、规划 (write_todos)、子代理 (task)
- Checkpointer 保持状态
- OpenSandboxBackend：阿里云开源沙箱（本地 Docker 部署）
- CompositeBackend：路由组合多个 backend
- StoreBackend：持久化存储
- StateBackend：临时状态
- 专业化子代理配置（researcher、coder、reporter）
- CompiledSubAgent：自定义 LangGraph 图
- 子代理权限继承与覆盖
- 多子代理协作流水线
- SKILL.md 文件格式（Frontmatter + Instructions）
- 渐进式披露机制（Match → Read → Execute）
- FilesystemBackend 加载技能库
- FilesystemPermission：声明式权限控制
- memory 参数自动注入上下文
- interrupt_on：人类介入机制（approve/edit/reject）
- PostgresStore：长期记忆持久化
:::

**单独运行此示例**（共 585 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson24/example_5.py
```

<<< @/../demos/lesson24/example_5.py

## 示例 6：真实编程场景架构 - 安全网与语义化工具

::: info 示例说明
**目标**：模拟工业级 AI 编程助手（如 Devin, Copilot Workspace）的设计模式

:::

**单独运行此示例**（共 310 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson24/example_6.py
```

<<< @/../demos/lesson24/example_6.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 切勿对生产环境的写/删/执行工具放开无审批自动执行；至少对破坏性操作配置 `interrupt_on`。
- 记忆文件（如 `AGENTS.md`）建议保持精炼，避免把过时或互相冲突的规则堆在一起。
:::

<LessonChecklist slug="lesson24" :items="[&quot;掌握为 Deep Agent 挂载长期记忆文件与用户偏好存储的方法&quot;, &quot;理解 `interrupt_on` 如何对指定工具触发人工介入审批（HITL）&quot;, &quot;能为不同角色配置最小权限原则（Least Privilege）的访问控制&quot;]" challenge="为 `write_file` 工具开启 `interrupt_on` 审批拦截，测试当人工选择“拒绝”时 Agent 是否能优雅解释而不会崩溃。" />
