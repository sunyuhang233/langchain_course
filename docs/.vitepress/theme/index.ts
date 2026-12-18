import { h } from 'vue'
import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import ReadingProgress from './components/ReadingProgress.vue'
import HomeDashboard from './components/HomeDashboard.vue'
import LessonHeader from './components/LessonHeader.vue'
import LessonChecklist from './components/LessonChecklist.vue'
import ImageLightbox from './components/ImageLightbox.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  Layout() {
    return h(DefaultTheme.Layout, null, {
      'layout-top': () => h(ReadingProgress),
      'layout-bottom': () => h(ImageLightbox)
    })
  },
  enhanceApp({ app }) {
    app.component('HomeDashboard', HomeDashboard)
    app.component('LessonHeader', LessonHeader)
    app.component('LessonChecklist', LessonChecklist)
  }
} satisfies Theme
