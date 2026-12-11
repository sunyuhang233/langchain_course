---
title: "Lesson 21: Backend 存储后端"
description: "掌握 Deep Agents 的各种 Backend 配置、对比和选择指南"
outline: [2, 3]
---

# Lesson 21：Backend 存储后端

<Badge type="tip" text="第六阶段：Deep Agents 框架" /> <Badge type="info" text="模块 6.2" /> <Badge type="info" text="共 8 个独立 Demo" />

::: tip 本课学习目标
**目标**：掌握 Deep Agents 的各种 Backend 配置、对比和选择指南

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

> 原始完整文件：`lesson21_deepagents_backends.py`（已保留在仓库根目录，下面每个示例均已拆分为可单独运行的独立脚本）

## 本课 Demo 列表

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
