---
title: "Lesson 21: Backend 存储后端"
description: "掌握 Deep Agents 的各种 Backend 配置、对比和选择指南"
outline: [2, 3]
---

# Lesson 21：Backend 存储后端

<LessonHeader slug="lesson21" stage="第六阶段：Deep Agents 框架" module-code="6.2" difficulty="架构" duration="约 45 分钟" :demo-count="8" source-file="lesson21_deepagents_backends.py" prerequisite="L20 Deep Agents 概述" prerequisite-link="/lessons/lesson20" :apis="[&quot;StateBackend&quot;, &quot;FilesystemBackend&quot;, &quot;StoreBackend&quot;, &quot;CompositeBackend&quot;, &quot;SandboxBackend&quot;]" />

## 核心概念导读

Deep Agents 的文件系统工具（ls/read/write/edit）底层由可插拔的 **Backend 存储后端** 驱动。本课全面剖析内存态 StateBackend、本地磁盘 FilesystemBackend、跨会话 StoreBackend、按路径分流的 CompositeBackend，以及安全隔离的沙箱执行后端。

::: tip 本课学习目标与知识点
**学习目标**：掌握 Deep Agents 的各种 Backend 配置、对比和选择指南

**核心知识点**：
- StateBackend：临时状态存储（默认）
- StoreBackend：LangGraph 持久化存储
- FilesystemBackend：本地文件持久化
- LocalShellBackend：本地 Shell 命令执行
- SandboxBackend：沙箱隔离（云端 API vs 本地 Docker）
- CompositeBackend：路由组合多个 backend
- OpenSandbox Backend：阿里云开源沙箱（本地 Docker 部署）- 示例 7
- 各 Backend 的对比和选择指南
:::

## 架构与执行脉络

```text
Agent 文件操作 (read / write / execute)
                │
      ┌─────────┴──────────┐
      ▼                    ▼
CompositeBackend 按路径路由：
  /scratch/*  ──▶ StateBackend (临时会话内存)
  /memories/* ──▶ StoreBackend (跨会话持久化)
  /workspace/* ─▶ Filesystem / SandboxBackend (真实磁盘或隔离容器)
```

## 本课 Demo 列表

> 原始完整文件 `lesson21_deepagents_backends.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：StateBackend 临时存储** | 见下方代码与注释 | `python demos/lesson21/example_1.py` |
| 2 | **示例 2：StoreBackend 持久化存储** | 见下方代码与注释 | `python demos/lesson21/example_2.py` |
| 3 | **示例 3：FilesystemBackend 本地持久化** | 见下方代码与注释 | `python demos/lesson21/example_3.py` |
| 4 | **示例 4：LocalShellBackend 本地 Shell** | 见下方代码与注释 | `python demos/lesson21/example_4.py` |
| 5 | **示例 5：SandboxBackend 沙箱隔离** | 见下方代码与注释 | `python demos/lesson21/example_5.py` |
| 6 | **示例 6：基于 Docker 容器的沙箱实现** | 见下方代码与注释 | `python demos/lesson21/example_6.py` |
| 7 | **示例 7：OpenSandboxBackend 本地沙箱** | 见下方代码与注释 | `python demos/lesson21/example_7.py` |
| 8 | **示例 8：CompositeBackend 组合使用** | 见下方代码与注释 | `python demos/lesson21/example_8.py` |

## 示例 1：StateBackend 临时存储

**单独运行此示例**（共 56 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson21/example_1.py
```

<<< @/../demos/lesson21/example_1.py

## 示例 2：StoreBackend 持久化存储

**单独运行此示例**（共 146 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson21/example_2.py
```

<<< @/../demos/lesson21/example_2.py

## 示例 3：FilesystemBackend 本地持久化

**单独运行此示例**（共 152 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson21/example_3.py
```

<<< @/../demos/lesson21/example_3.py

## 示例 4：LocalShellBackend 本地 Shell

**单独运行此示例**（共 104 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson21/example_4.py
```

<<< @/../demos/lesson21/example_4.py

## 示例 5：SandboxBackend 沙箱隔离

**单独运行此示例**（共 91 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson21/example_5.py
```

<<< @/../demos/lesson21/example_5.py

## 示例 6：基于 Docker 容器的沙箱实现

**单独运行此示例**（共 285 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson21/example_6.py
```

<<< @/../demos/lesson21/example_6.py

## 示例 7：OpenSandboxBackend 本地沙箱

**单独运行此示例**（共 235 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson21/example_7.py
```

<<< @/../demos/lesson21/example_7.py

## 示例 8：CompositeBackend 组合使用

**单独运行此示例**（共 167 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson21/example_8.py
```

<<< @/../demos/lesson21/example_8.py

## 附录：OpenSandboxBackend 自定义后端实现

本课 `example_7` / `example_8` 使用了自定义沙箱后端模块 `lesson21_OpenSandboxBackend.py`，完整源码如下：

<<< @/../lesson21_OpenSandboxBackend.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 使用 `FilesystemBackend` 操作真实本地目录时，务必限定根目录边界（virtual_mode / root_dir），防止 Agent 误改仓库外的文件。
- 允许 Agent 执行 Shell / Python 代码时，生产环境一定要使用 `SandboxBackend` 隔离容器，避免宿主机安全风险。
:::

<LessonChecklist slug="lesson21" :items="[&quot;能根据场景在 StateBackend、FilesystemBackend、StoreBackend 和 SandboxBackend 间做出正确选型&quot;, &quot;掌握 `CompositeBackend` 按路径前缀组合多种存储后端的技巧&quot;, &quot;了解自定义 SandboxBackend（参见本页附录 `lesson21_OpenSandboxBackend.py`）的扩展接口&quot;]" challenge="配置一个 `CompositeBackend`：让 `/notes/` 写入持久化 Store，让 `/tmp/` 仅保存在当前会话的 State 中，运行并验证两者生命周期差异。" />
