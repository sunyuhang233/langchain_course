import { defineConfig } from 'vitepress'
import sidebar from './sidebar.json'

export default defineConfig({
  lang: 'zh-CN',
  title: 'LangChain 学习笔记',
  description: '从零基础到精通：27 节系统课程 · 154 个独立可运行 Demo，涵盖 LangChain、RAG、LangGraph、多代理与 Deep Agents',
  base: '/langchain_course/',
  cleanUrls: true,
  lastUpdated: true,

  markdown: {
    lineNumbers: true
  },

  themeConfig: {
    siteTitle: 'LangChain 学习站',
    nav: [
      { text: '首页', link: '/' },
      { text: '快速开始', link: '/guide/getting-started' },
      { text: '课程大纲', link: '/guide/curriculum' },
      { text: '开始学习 (L01)', link: '/lessons/lesson01' },
      {
        text: 'B站视频课程',
        link: 'https://www.bilibili.com/video/BV1BnDxBaEdP'
      }
    ],

    sidebar,

    outline: {
      level: [2, 3],
      label: '本页 Demo 目录'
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
            buttonText: '搜索课程或知识点',
            buttonAriaLabel: '搜索课程或知识点'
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
      message: '基于 VitePress 构建 · 专为 LangChain 初学者整理的拆分式代码学习站',
      copyright: 'sunyuhang233/langchain_course'
    }
  }
})
