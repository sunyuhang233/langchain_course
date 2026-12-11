import { ref, computed } from 'vue'

const STORAGE_KEY = 'lc_course_completed_lessons_v1'
const CHECKLIST_KEY = 'lc_course_checklists_v1'
const LAST_VISITED_KEY = 'lc_course_last_visited_v1'

export const TOTAL_LESSONS = 27

const completedSet = ref<Set<string>>(new Set())
const checklistMap = ref<Record<string, boolean[]>>({})
const lastVisited = ref<string>('lesson01')
let initialized = false

function loadFromStorage() {
  if (initialized || typeof window === 'undefined') return
  initialized = true
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY)
    if (raw) {
      const parsed = JSON.parse(raw)
      if (Array.isArray(parsed)) {
        completedSet.value = new Set(parsed)
      }
    }
    const rawCheck = window.localStorage.getItem(CHECKLIST_KEY)
    if (rawCheck) {
      checklistMap.value = JSON.parse(rawCheck) || {}
    }
    const last = window.localStorage.getItem(LAST_VISITED_KEY)
    if (last) {
      lastVisited.value = last
    }
  } catch {
    // ignore storage errors
  }
}

function saveCompleted() {
  if (typeof window === 'undefined') return
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(Array.from(completedSet.value)))
  } catch {
    // ignore
  }
}

function saveChecklists() {
  if (typeof window === 'undefined') return
  try {
    window.localStorage.setItem(CHECKLIST_KEY, JSON.stringify(checklistMap.value))
  } catch {
    // ignore
  }
}

export function useLearningProgress() {
  loadFromStorage()

  const completedCount = computed(() => completedSet.value.size)
  const progressPercent = computed(() =>
    Math.round((completedSet.value.size / TOTAL_LESSONS) * 100)
  )

  function isCompleted(slug: string): boolean {
    return completedSet.value.has(slug)
  }

  function toggleCompleted(slug: string) {
    const next = new Set(completedSet.value)
    if (next.has(slug)) {
      next.delete(slug)
    } else {
      next.add(slug)
    }
    completedSet.value = next
    saveCompleted()
  }

  function markCompleted(slug: string) {
    if (!completedSet.value.has(slug)) {
      const next = new Set(completedSet.value)
      next.add(slug)
      completedSet.value = next
      saveCompleted()
    }
  }

  function recordVisit(slug: string) {
    lastVisited.value = slug
    if (typeof window !== 'undefined') {
      try {
        window.localStorage.setItem(LAST_VISITED_KEY, slug)
      } catch {
        // ignore
      }
    }
  }

  function getChecklistState(slug: string, count: number): boolean[] {
    const existing = checklistMap.value[slug]
    if (existing && existing.length === count) return existing
    return Array.from({ length: count }, (_, i) => Boolean(existing?.[i]))
  }

  function toggleChecklistItem(slug: string, index: number, count: number) {
    const current = getChecklistState(slug, count).slice()
    current[index] = !current[index]
    checklistMap.value = {
      ...checklistMap.value,
      [slug]: current
    }
    saveChecklists()
  }

  function getNextRecommendedSlug(): string {
    for (let i = 1; i <= TOTAL_LESSONS; i++) {
      const slug = `lesson${String(i).padStart(2, '0')}`
      if (!completedSet.value.has(slug)) return slug
    }
    return lastVisited.value || 'lesson01'
  }

  function resetAll() {
    completedSet.value = new Set()
    checklistMap.value = {}
    lastVisited.value = 'lesson01'
    saveCompleted()
    saveChecklists()
  }

  return {
    completedSet,
    completedCount,
    progressPercent,
    lastVisited,
    isCompleted,
    toggleCompleted,
    markCompleted,
    recordVisit,
    getChecklistState,
    toggleChecklistItem,
    getNextRecommendedSlug,
    resetAll
  }
}
