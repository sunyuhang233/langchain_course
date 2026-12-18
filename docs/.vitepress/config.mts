import { defineConfig } from 'vitepress'
import sidebar from './sidebar.json'

export default defineConfig({
  lang: 'zh-CN',
  title: 'LangChain 学习站',
  description: '27 节系统实战课程 · 154 个独立可运行 Demo，系统掌握 LangChain、RAG、LangGraph、多代理协作与 Deep Agents',
  base: '/langchain_course/',
  cleanUrls: true,
  lastUpdated: true,

  head: [
    ['meta', { name: 'theme-color', content: '#0f766e' }],
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/langchain_course/logo.svg' }]
  ],

  markdown: {
    lineNumbers: true
  },

  themeConfig: {
    logo: '/logo.svg',
    siteTitle: 'LangChain 学习站',
    nav: [
      { text: '首页', link: '/' },
      { text: '快速开始', link: '/guide/getting-started' },
      { text: '课程大纲', link: '/guide/curriculum' },
      { text: '开始学习 (L01)', link: '/lessons/lesson01' },
      { text: 'Agent 学习', link: '/agent/01-streamable-http' }
    ],

    sidebar,

    outline: {
      level: [2, 3],
      label: '本页导航'
    },

    docFooter: {
      prev: '上一课',
      next: '下一课'
    },

    lastUpdated: {
      text: '最后更新于'
    },

    darkModeSwitchLabel: '外观',
    lightModeSwitchTitle: '切换到浅色模式',
    darkModeSwitchTitle: '切换到深色模式',
    sidebarMenuLabel: '课程目录',
    returnToTopLabel: '回到顶部',

    search: {
      provider: 'local',
      options: {
        translations: {
          button: {
            buttonText: '搜索课程或 API...',
            buttonAriaLabel: '搜索课程或 API'
          },
          modal: {
            noResultsText: '没有找到相关内容',
            resetButtonTitle: '清除查询条件',
            footer: {
              selectText: '选择',
              navigateText: '切换',
              closeText: '关闭'
            }
          }
        }
      }
    },

    socialLinks: [
      { icon: 'github', link: 'https://github.com/sunyuhang233/langchain_course' }
    ],

    editLink: {
      pattern: 'https://github.com/sunyuhang233/langchain_course/edit/main/docs/:path',
      text: '在 GitHub 上编辑此页'
    },

    footer: {
      message: 'LangChain 互动式代码学习站 · 27 节实战课程 · 154 个独立可运行 Demo',
      copyright: 'sunyuhang233/langchain_course'
    }
  }
})
