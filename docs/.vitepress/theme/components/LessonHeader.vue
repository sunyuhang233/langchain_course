<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { withBase } from 'vitepress'
import { useLearningProgress, TOTAL_LESSONS } from '../useLearningProgress'

interface Props {
  slug: string
  stage: string
  moduleCode?: string
  difficulty?: string
  duration?: string
  demoCount: number
  prerequisite?: string
  prerequisiteLink?: string
  apis?: string[]
  sourceFile: string
}

const props = withDefaults(defineProps<Props>(), {
  moduleCode: '',
  difficulty: '入门',
  duration: '约 25 分钟',
  prerequisite: '',
  prerequisiteLink: '',
  apis: () => []
})

const { isCompleted, toggleCompleted, recordVisit, completedCount } = useLearningProgress()

const done = computed(() => isCompleted(props.slug))

const difficultyClass = computed(() => {
  if (props.difficulty.includes('架构') || props.difficulty.includes('高级')) return 'level-hard'
  if (props.difficulty.includes('进阶') || props.difficulty.includes('实战')) return 'level-mid'
  return 'level-easy'
})

onMounted(() => {
  recordVisit(props.slug)
})
</script>

<template>
  <div class="lc-lesson-header">
    <div class="lc-lesson-header-top">
      <div class="lc-lesson-badges">
        <span class="lc-pill lc-pill-stage">{{ stage }}</span>
        <span v-if="moduleCode" class="lc-pill lc-pill-muted">模块 {{ moduleCode }}</span>
        <span class="lc-pill" :class="difficultyClass">{{ difficulty }}</span>
        <span class="lc-pill lc-pill-muted">⏱ {{ duration }}</span>
        <span class="lc-pill lc-pill-muted">🧩 {{ demoCount }} 个独立 Demo</span>
      </div>

      <button
        type="button"
        class="lc-complete-btn"
        :class="{ 'is-done': done }"
        @click="toggleCompleted(slug)"
      >
        <span class="lc-complete-icon">{{ done ? '✓' : '○' }}</span>
        <span>{{ done ? '已学完本课' : '标记为已学完' }}</span>
      </button>
    </div>

    <div class="lc-lesson-meta-row">
      <div class="lc-meta-item">
        <span class="lc-meta-label">完整源码</span>
        <code class="lc-meta-code">{{ sourceFile }}</code>
      </div>
      <div v-if="prerequisite" class="lc-meta-item">
        <span class="lc-meta-label">前置建议</span>
        <a v-if="prerequisiteLink" :href="withBase(prerequisiteLink)" class="lc-meta-link">
          {{ prerequisite }} →
        </a>
        <span v-else class="lc-meta-text">{{ prerequisite }}</span>
      </div>
      <div class="lc-meta-item lc-meta-progress">
        <span class="lc-meta-label">总进度</span>
        <span class="lc-meta-text">{{ completedCount }} / {{ TOTAL_LESSONS }} 课</span>
      </div>
    </div>

    <div v-if="apis && apis.length" class="lc-api-strip">
      <span class="lc-api-label">核心 API</span>
      <div class="lc-api-chips">
        <code v-for="api in apis" :key="api" class="lc-api-chip">{{ api }}</code>
      </div>
    </div>
  </div>
</template>
