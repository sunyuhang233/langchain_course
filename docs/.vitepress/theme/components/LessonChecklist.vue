<script setup lang="ts">
import { computed } from 'vue'
import { useLearningProgress } from '../useLearningProgress'

interface Props {
  slug: string
  items: string[]
  challenge?: string
}

const props = withDefaults(defineProps<Props>(), {
  challenge: ''
})

const { getChecklistState, toggleChecklistItem, isCompleted, markCompleted, toggleCompleted } =
  useLearningProgress()

const states = computed(() => getChecklistState(props.slug, props.items.length))
const checkedCount = computed(() => states.value.filter(Boolean).length)
const allChecked = computed(
  () => props.items.length > 0 && checkedCount.value === props.items.length
)
const lessonDone = computed(() => isCompleted(props.slug))

function onToggleItem(idx: number) {
  toggleChecklistItem(props.slug, idx, props.items.length)
}
</script>

<template>
  <section class="lc-checklist-card">
    <div class="lc-checklist-head">
      <div>
        <div class="lc-checklist-eyebrow">学完自测 & 动手巩固</div>
        <h3 class="lc-checklist-title">本课掌握度检查清单</h3>
      </div>
      <div class="lc-checklist-counter">
        {{ checkedCount }} / {{ items.length }} 已勾选
      </div>
    </div>

    <ul class="lc-checklist-list">
      <li
        v-for="(item, idx) in items"
        :key="idx"
        class="lc-checklist-item"
        :class="{ 'is-checked': states[idx] }"
        @click="onToggleItem(idx)"
      >
        <span class="lc-checkbox-box" role="checkbox" :aria-checked="states[idx]">
          <span v-if="states[idx]">✓</span>
        </span>
        <span class="lc-checkbox-text">{{ item }}</span>
      </li>
    </ul>

    <div v-if="challenge" class="lc-challenge-box">
      <div class="lc-challenge-label">💡 课后微实战挑战</div>
      <p class="lc-challenge-text">{{ challenge }}</p>
    </div>

    <div class="lc-checklist-footer">
      <span class="lc-checklist-hint">
        {{ allChecked ? '全部自测项已掌握，可以打卡进入下一课！' : '建议先跑通本课 Demo，再逐项勾选确认理解。' }}
      </span>
      <button
        type="button"
        class="lc-complete-btn"
        :class="{ 'is-done': lessonDone }"
        @click="lessonDone ? toggleCompleted(slug) : markCompleted(slug)"
      >
        <span class="lc-complete-icon">{{ lessonDone ? '✓' : '★' }}</span>
        <span>{{ lessonDone ? '本课已打卡完成' : '完成本课打卡' }}</span>
      </button>
    </div>
  </section>
</template>
