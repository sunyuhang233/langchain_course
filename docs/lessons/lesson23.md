---
title: "Lesson 23: 技能系统 (Skills)"
description: "深入掌握 Skills 系统，包括 SKILL.md 格式、渐进式披露机制、技能加载和实战应用"
outline: [2, 3]
---

# Lesson 23：技能系统 (Skills)

<LessonHeader slug="lesson23" stage="第六阶段：Deep Agents 框架" module-code="6.3" difficulty="架构" duration="约 40 分钟" :demo-count="6" source-file="lesson23_deepagents_skills.py" prerequisite="L22 子代理系统" prerequisite-link="/lessons/lesson22" :apis="[&quot;skills&quot;, &quot;SKILL.md&quot;, &quot;Backend + Skills&quot;, &quot;Personalized Assistant&quot;]" />

## 核心概念导读

Skills（技能系统）是把团队 SOP、领域最佳实践、模板和脚本打包成标准化目录（`SKILL.md`）的现代范式。本课结合本仓库 `skills/` 目录实战演练 Deep Agents 如何发现、按需读取并执行技能，打造可复用、可扩展的个性化专家助手。

::: tip 本课学习目标与知识点
**学习目标**：深入掌握 Skills 系统，包括 SKILL.md 格式、渐进式披露机制、技能加载和实战应用

**核心知识点**：
- Skills 系统核心概念和设计理念
- SKILL.md 文件格式详解（Frontmatter + Instructions）
- 渐进式披露三阶段（Match → Read → Execute）
- 不同 Backend 的技能加载方式
- 实战：创建专业领域技能库
:::

## 架构与执行脉络

```text
skills/<skill-name>/SKILL.md (YAML 元数据 + 详细操作规范)
               │
               ▼  启动时扫描轻量元信息
    命中场景 ─▶ 按需读取 SKILL.md 全文 ─▶ 按规范调用工具交付成果
```

## 本课 Demo 列表

> 原始完整文件 `lesson23_deepagents_skills.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：StateBackend 加载技能** | 掌握使用 StateBackend 时如何提供技能文件 | `python demos/lesson23/example_1.py` |
| 2 | **示例 2：FilesystemBackend 加载技能** | 掌握使用 FilesystemBackend 从本地磁盘加载技能 | `python demos/lesson23/example_2.py` |
| 3 | **示例3：StoreBackend存储后端** | 见下方代码与注释 | `python demos/lesson23/example_3.py` |
| 4 | **示例 4** | 见下方代码与注释 | `python demos/lesson23/example_4.py` |
| 5 | **示例 5：SandboxBackend 沙箱隔离** | 见下方代码与注释 | `python demos/lesson23/example_5.py` |
| 6 | **示例 6：Skills 继承规则 - 主代理与子代理的技能分配** | 理解主代理和子代理之间的 Skills 继承关系 | `python demos/lesson23/example_6.py` |

## 示例 1：StateBackend 加载技能

::: info 示例说明
**目标**：掌握使用 StateBackend 时如何提供技能文件

**要点**：
- create_file_data() 函数使用
- invoke 时传入 files 参数
- 适合场景和限制
:::

**单独运行此示例**（共 184 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson23/example_1.py
```

<<< @/../demos/lesson23/example_1.py

## 示例 2：FilesystemBackend 加载技能

::: info 示例说明
**目标**：掌握使用 FilesystemBackend 从本地磁盘加载技能

**要点**：
- 创建技能目录结构
- 配置 FilesystemBackend
- 路径映射关系
:::

**单独运行此示例**（共 151 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson23/example_2.py
```

<<< @/../demos/lesson23/example_2.py

## 示例3：StoreBackend存储后端

**单独运行此示例**（共 60 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson23/example_3.py
```

<<< @/../demos/lesson23/example_3.py

## 示例 4

**单独运行此示例**（共 188 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson23/example_4.py
```

<<< @/../demos/lesson23/example_4.py

## 示例 5：SandboxBackend 沙箱隔离

::: info 示例说明
**要点**：
- /skills/ 路径：使用 FilesystemBackend 从本地读取 SKILL.md 文件
- 默认路径：使用 OpenSandboxBackend 执行代码（沙箱环境）
- 中间件：在执行前将 skills 文件同步到沙箱，以便技能中的脚本可以在沙箱中运行
- 日志包装器：打印每个操作实际在哪个 backend 执行
:::

**单独运行此示例**（共 464 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson23/example_5.py
```

<<< @/../demos/lesson23/example_5.py

## 示例 6：Skills 继承规则 - 主代理与子代理的技能分配

::: info 示例说明
**目标**：理解主代理和子代理之间的 Skills 继承关系

**要点**：
- 主代理和 GP 子代理共享 skills
- 自定义子代理只使用自己的 skills
- 技能隔离的必要性
:::

**单独运行此示例**（共 147 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson23/example_6.py
```

<<< @/../demos/lesson23/example_6.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- `SKILL.md` 顶部的 `name` 和 `description` 是触发技能的关键路由依据，写明“什么时候用、什么时候不用”能显著减少误触发。
- 技能目录路径需与 Backend 挂载路径保持一致，否则 Agent 读不到技能正文。
:::

<LessonChecklist slug="lesson23" :items="[&quot;理解标准 `SKILL.md` 的目录结构与元数据规范&quot;, &quot;掌握将 `skills/` 目录与 Deep Agents Backend 协同挂载的方法&quot;, &quot;能够把日常重复性工作流沉淀为一个可复用的 Skill&quot;]" challenge="在仓库 `skills/` 目录下新建一个你自己的小技能（如 `weekly-report/SKILL.md`），定义周报格式规范并让 Agent 按规范生成一份周报。" />
