<script setup lang="ts">
import { computed } from 'vue'
import { withBase } from 'vitepress'
import { useLearningProgress, TOTAL_LESSONS } from '../useLearningProgress'

interface StageLesson {
  num: number
  slug: string
  title: string
}

interface StageItem {
  id: string
  index: string
  title: string
  subtitle: string
  level: string
  lessons: StageLesson[]
}

const STAGES: StageItem[] = [
  {
    id: 'stage-1',
    index: '01',
    title: '基础入门',
    subtitle: '环境配置、模型与消息、工具装饰器、提示词与中间件',
    level: '入门',
    lessons: [
      { num: 1, slug: 'lesson01', title: '环境搭建与快速入门' },
      { num: 2, slug: 'lesson02', title: '模型与消息' },
      { num: 3, slug: 'lesson03', title: '工具高级用法' },
      { num: 4, slug: 'lesson04', title: '提示词与中间件' }
    ]
  },
  {
    id: 'stage-2',
    index: '02',
    title: 'LangChain 核心应用',
    subtitle: 'ReAct Agent、RAG 检索增强、SQL Agent 与上下文工程',
    level: '实战',
    lessons: [
      { num: 5, slug: 'lesson05', title: 'Agent 基础' },
      { num: 6, slug: 'lesson06', title: 'RAG 系统构建' },
      { num: 7, slug: 'lesson07', title: 'SQL Agent' },
      { num: 8, slug: 'lesson08', title: '上下文工程' }
    ]
  },
  {
    id: 'stage-3',
    index: '03',
    title: '记忆系统',
    subtitle: '线程级短期对话记忆与跨会话长期 Store 持久化检索',
    level: '进阶',
    lessons: [
      { num: 9, slug: 'lesson09', title: '短期记忆' },
      { num: 10, slug: 'lesson10', title: '长期记忆' }
    ]
  },
  {
    id: 'stage-4',
    index: '04',
    title: 'LangGraph 深度掌握',
    subtitle: 'StateGraph 状态图、子图、时间旅行、HITL 中断与流式输出',
    level: '进阶',
    lessons: [
      { num: 11, slug: 'lesson11', title: 'LangGraph 基础' },
      { num: 12, slug: 'lesson12', title: 'LangGraph 高级用法' },
      { num: 13, slug: 'lesson13', title: '持久化与流式输出' },
      { num: 14, slug: 'lesson14', title: 'LangGraph 实战' }
    ]
  },
  {
    id: 'stage-5',
    index: '05',
    title: '多代理协作系统',
    subtitle: 'Subagents 委托、Handoffs 交接、Router 路由与混合工作流',
    level: '架构',
    lessons: [
      { num: 15, slug: 'lesson15', title: '多代理基础' },
      { num: 16, slug: 'lesson16', title: '代理交接 (Handoffs)' },
      { num: 17, slug: 'lesson17', title: '路由器 (Router)' },
      { num: 18, slug: 'lesson18', title: '多代理工具系统' },
      { num: 19, slug: 'lesson19', title: '自定义工作流' }
    ]
  },
  {
    id: 'stage-6',
    index: '06',
    title: 'Deep Agents 框架',
    subtitle: '深度研究代理、Backend 沙箱、子代理、Skills 技能与 ACP/MCP',
    level: '架构',
    lessons: [
      { num: 20, slug: 'lesson20', title: 'Deep Agents 概述' },
      { num: 21, slug: 'lesson21', title: 'Backend 存储后端' },
      { num: 22, slug: 'lesson22', title: '子代理系统' },
      { num: 23, slug: 'lesson23', title: '技能系统 (Skills)' },
      { num: 24, slug: 'lesson24', title: '记忆与权限控制' },
      { num: 25, slug: 'lesson25', title: 'ACP 与 MCP 协议' }
    ]
  },
  {
    id: 'stage-7',
    index: '07',
    title: '可观测性与评估测试',
    subtitle: 'Langfuse 链路追踪、Token 成本监控与 Prompt 版本管理',
    level: '工程化',
    lessons: [{ num: 26, slug: 'lesson26', title: 'Langfuse 可观测性与测试' }]
  },
  {
    id: 'stage-8',
    index: '08',
    title: '部署与交互界面',
    subtitle: 'Agent Chat UI 本地联调与生产环境上线实践',
    level: '工程化',
    lessons: [{ num: 27, slug: 'lesson27', title: 'Agent Chat UI 与部署' }]
  }
]

const { completedCount, progressPercent, isCompleted, getNextRecommendedSlug, resetAll } =
  useLearningProgress()

const nextSlug = computed(() => getNextRecommendedSlug())
const nextLabel = computed(() => {
  const num = nextSlug.value.replace('lesson', '')
  return completedCount.value === 0 ? `开始第 ${num} 课` : `继续学习 L${num}`
})

function stageCompletedCount(stage: StageItem): number {
  return stage.lessons.filter((l) => isCompleted(l.slug)).length
}
</script>

<template>
  <div class="lc-home-dashboard">
    <!-- 顶部进度与快捷入口 -->
    <div class="lc-progress-banner">
      <div class="lc-progress-banner-left">
        <div class="lc-banner-eyebrow">MY LEARNING PROGRESS</div>
        <div class="lc-banner-title-row">
          <h2 class="lc-banner-title">你的学习进度</h2>
          <span class="lc-banner-stat">
            已完成 <strong>{{ completedCount }}</strong> / {{ TOTAL_LESSONS }} 课（{{ progressPercent }}%）
          </span>
        </div>
        <div class="lc-progress-rail">
          <div class="lc-progress-fill" :style="{ width: `${progressPercent}%` }" />
        </div>
      </div>

      <div class="lc-progress-banner-actions">
        <a :href="withBase(`/lessons/${nextSlug}`)" class="lc-cta-primary">
          {{ nextLabel }} →
        </a>
        <button
          v-if="completedCount > 0"
          type="button"
          class="lc-cta-ghost"
          @click="resetAll"
        >
          重置进度
        </button>
      </div>
    </div>

    <!-- 8 大阶段路线图 -->
    <div class="lc-roadmap-header">
      <div>
        <div class="lc-banner-eyebrow">CURRICULUM ROADMAP</div>
        <h2 class="lc-roadmap-heading">8 大阶段系统学习路线</h2>
      </div>
      <p class="lc-roadmap-desc">
        每节课均包含「概念导读 + 架构流程 + 核心 API 速查 + 可单独运行的 Demo 脚本 + 常见踩坑 + 自测清单」
      </p>
    </div>

    <div class="lc-stage-grid">
      <div v-for="stage in STAGES" :key="stage.id" class="lc-stage-card">
        <div class="lc-stage-card-top">
          <span class="lc-stage-num">STAGE {{ stage.index }}</span>
          <span class="lc-stage-badge">{{ stage.level }}</span>
        </div>

        <h3 class="lc-stage-title">{{ stage.title }}</h3>
        <p class="lc-stage-sub">{{ stage.subtitle }}</p>

        <div class="lc-stage-lessons">
          <a
            v-for="lesson in stage.lessons"
            :key="lesson.slug"
            :href="withBase(`/lessons/${lesson.slug}`)"
            class="lc-stage-lesson-link"
            :class="{ 'is-done': isCompleted(lesson.slug) }"
          >
            <span class="lc-lesson-dot">{{ isCompleted(lesson.slug) ? '✓' : `L${String(lesson.num).padStart(2, '0')}` }}</span>
            <span class="lc-lesson-name">{{ lesson.title }}</span>
          </a>
        </div>

        <div class="lc-stage-footer">
          <span class="lc-stage-progress-text">
            {{ stageCompletedCount(stage) }} / {{ stage.lessons.length }} 课已完成
          </span>
          <a :href="withBase(`/lessons/${stage.lessons[0].slug}`)" class="lc-stage-enter">
            进入阶段 →
          </a>
        </div>
      </div>
    </div>
  </div>
</template>
