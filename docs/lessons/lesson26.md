---
title: "Lesson 26: Langfuse 可观测性与测试"
description: "掌握 Langfuse 代码集成、UI 分析、测试策略、评估系统与生产部署"
outline: [2, 3]
---

# Lesson 26：Langfuse 可观测性与测试

<LessonHeader slug="lesson26" stage="第七阶段：可观测性与测试" module-code="7.1 &amp; 7.2 &amp; 7.4" difficulty="工程化" duration="约 40 分钟" :demo-count="8" source-file="lesson26_langfuse_observability_testing.py" prerequisite="L20 Deep Agents 概述" prerequisite-link="/lessons/lesson20" :apis="[&quot;Langfuse&quot;, &quot;CallbackHandler&quot;, &quot;Trace &amp; Span&quot;, &quot;Prompt Management&quot;, &quot;Evaluation&quot;]" />

## 核心概念导读

没有可观测性的 AI 应用上线就是“盲人摸象”。本课围绕开源可观测平台 **Langfuse**，系统实战：全链路 Trace/Span 追踪、Token 成本与延迟监控、Prompt 云端版本管理，以及基于数据集的自动化回归评估（Eval）。

::: tip 本课学习目标与知识点
**学习目标**：掌握 Langfuse 代码集成、UI 分析、测试策略、评估系统与生产部署

**核心知识点**：
- Langfuse CallbackHandler 注入与自动追踪
- UI 侧 Trace/Span/Token 分析
- 单元测试与集成测试模式
- LLM-as-Judge 评估与轨迹匹配
- 评估结果回传 Langfuse
- 部署策略与模式（本地/云端/混合）
- 扩展与优化技巧
- 生产环境配置
- 安全最佳实践
- LangSmith vs LangFuse：监控工具选择
:::

## 架构与执行脉络

```text
Agent 运行 ─▶ CallbackHandler 自动采集 Trace / Span / Token / Cost
                                      │
                                      ▼
              Langfuse 控制台 ─▶ 定位慢节点 / 坏回答 ─▶ 数据集回归评测
```

## 本课 Demo 列表

> 原始完整文件 `lesson26_langfuse_observability_testing.py` 已保留在仓库根目录；下方每个示例均已拆分为独立脚本，可直接单行命令运行。

| 序号 | 示例主题 | 学习目标 | 单独运行命令 |
| :--- | :--- | :--- | :--- |
| 1 | **示例 1：Langfuse 代码集成与基础追踪** | 掌握 CallbackHandler 注入与自动追踪机制 | `python demos/lesson26/example_1.py` |
| 2 | **示例 2：测试策略（单元测试 / 集成测试 / Mock）** | 掌握 Agent 测试的三种核心模式 | `python demos/lesson26/example_2.py` |
| 3 | **示例 3：评估系统（轨迹匹配 / LLM-as-Judge / 结果回传）** | 掌握 Agent 输出的自动化评估方法 | `python demos/lesson26/example_3.py` |
| 4 | **示例 4：综合实战 - Agent + Langfuse + 评估流水线** | 将追踪、测试、评估整合为完整可观测工作流 | `python demos/lesson26/example_4.py` |
| 5 | **示例 5：部署策略** | 了解不同的 Agent 部署模式与策略 | `python demos/lesson26/example_5.py` |
| 6 | **示例 6：LangFuse 安装与配置指南** | 掌握 LangFuse 的两种部署方式 | `python demos/lesson26/example_6.py` |
| 7 | **示例 7：LangFuse 用户反馈收集** | 掌握如何记录用户反馈（评分） | `python demos/lesson26/example_7.py` |
| 8 | **示例 8：LangChain 集成演示** | 掌握 Langfuse 与 LangChain 的集成方式 | `python demos/lesson26/example_8.py` |

## 示例 1：Langfuse 代码集成与基础追踪

::: info 示例说明
**目标**：掌握 CallbackHandler 注入与自动追踪机制

**要点**：
- 环境变量配置（LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_HOST）
- CallbackHandler 初始化与注入
- 自动追踪（Tracing）与 Span 生成
- UI 侧操作说明（注释讲解）
:::

**单独运行此示例**（共 96 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson26/example_1.py
```

<<< @/../demos/lesson26/example_1.py

## 示例 2：测试策略（单元测试 / 集成测试 / Mock）

::: info 示例说明
**目标**：掌握 Agent 测试的三种核心模式

**要点**：
- 单元测试：节点/工具/路由逻辑隔离测试
- 集成测试：端到端流程与多 Agent 协作
- Mock 外部依赖：避免测试依赖真实 API
:::

**单独运行此示例**（共 92 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson26/example_2.py
```

<<< @/../demos/lesson26/example_2.py

## 示例 3：评估系统（轨迹匹配 / LLM-as-Judge / 结果回传）

::: info 示例说明
**目标**：掌握 Agent 输出的自动化评估方法

**要点**：
- 轨迹匹配评估（严格/无序/子集）
- LLM-as-Judge 评估脚本编写
- 评估分数结构化回传 Langfuse
:::

**单独运行此示例**（共 137 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson26/example_3.py
```

<<< @/../demos/lesson26/example_3.py

## 示例 4：综合实战 - Agent + Langfuse + 评估流水线

::: info 示例说明
**目标**：将追踪、测试、评估整合为完整可观测工作流

**要点**：
- Agent 创建与 Langfuse 注入
- 自动化测试触发
- 评估分数回传与 UI 关联
- 完整工作流编排
:::

**单独运行此示例**（共 85 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson26/example_4.py
```

<<< @/../demos/lesson26/example_4.py

## 示例 5：部署策略

::: info 示例说明
**目标**：了解不同的 Agent 部署模式与策略

**要点**：
- 本地部署
- 云端部署
- 混合部署
- 部署模式对比
- 灰度发布
:::

**单独运行此示例**（共 228 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson26/example_5.py
```

<<< @/../demos/lesson26/example_5.py

## 示例 6：LangFuse 安装与配置指南

::: info 示例说明
**目标**：掌握 LangFuse 的两种部署方式

**要点**：
- 云服务配置
- 自部署配置
- LangChain 集成
- 验证安装
:::

**单独运行此示例**（共 186 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson26/example_6.py
```

<<< @/../demos/lesson26/example_6.py

## 示例 7：LangFuse 用户反馈收集

::: info 示例说明
**目标**：掌握如何记录用户反馈（评分）

**要点**：
- 创建 Trace
- 记录评分 (Score)
- 添加注释
- 描述评分的指标，如 'user_feedback'（用户反馈）、'toxicity'（毒性检测）、'latency'（延迟）
- 具体的评分值，如 1.0（好评/满分）、0.0（差评/零分）、5（5星）、0.85（准确率）
- 评分的理由或备注信息，如 "回答非常准确"、"包含敏感词"、"耗时太长"
- 用户在聊天界面点击"点赞（👍）"或"点踩（👎）"
- 代码中通常表现为 value=1.0 (好评) 或 value=0.0 (差评)
- 使用更强的模型（如 GPT-4）给另一个模型的输出打分
- 用于监控模型质量、对比 Prompt 版本效果
- 记录非质量类的数值指标，如耗时 (Latency)、成本 (Cost)、Token 数
- 用于性能监控和成本分析
- 看大盘趋势：最近一周的用户满意度（点赞率）是上升还是下降？
- 找坏案例 (Bad Cases)：快速筛选出所有 value=0.0 的 Trace，分析原因
- 对比实验：修改 Prompt 后，新版本的平均分是否比旧版本高？
:::

**单独运行此示例**（共 106 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson26/example_7.py
```

<<< @/../demos/lesson26/example_7.py

## 示例 8：LangChain 集成演示

::: info 示例说明
**目标**：掌握 Langfuse 与 LangChain 的集成方式

**要点**：
- 手动追踪 (Manual Tracing)
- 嵌套 Span 管理
- 兼容 LangGraph 规范
:::

**单独运行此示例**（共 90 行，已自动包含所需依赖和辅助函数）：

```bash
python demos/lesson26/example_8.py
```

<<< @/../demos/lesson26/example_8.py

## 常见踩坑与排错指南

::: warning 实战避坑提示
- 在短生命周期脚本中运行完 Langfuse 回调后，记得调用 `langfuse.flush()`，避免进程退出太快导致最后几条 Trace 还没发出去。
- 不要把未脱敏的用户敏感信息直接原样上报到第三方云端监控，生产环境建议私有化部署 Langfuse 或先做脱敏处理。
:::

<LessonChecklist slug="lesson26" :items="[&quot;能在 Langfuse 界面读懂一次复杂 Agent 调用的 Trace 树、每步耗时与 Token 消耗&quot;, &quot;掌握将 Prompt 从代码解耦到 Langfuse 进行版本管理的方法&quot;, &quot;理解构建黄金测试集（Dataset）与自动化评估指标对迭代 Agent 的价值&quot;]" challenge="用 Langfuse 对比同一任务在两个不同 Prompt 版本下的输出质量和 Token 消耗，记录下你的优化结论。" />
