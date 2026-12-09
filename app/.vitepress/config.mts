import { defineConfig } from 'vitepress'

export default defineConfig({
  lang: 'en-US',
  title: 'Deutsch Practice',
  description:
    'Interactive A1-B2 drills generated from the Deutsch study corpus, with Anki export.',
  base: '/learn-deutsch/',
  themeConfig: {
    nav: [
      { text: 'Home', link: '/' },
      { text: 'Vocabulary', link: '/vocabulary' },
      { text: 'Verbs', link: '/verbs' },
      { text: 'Browse', link: '/browse' },
    ],
    sidebar: false,
    outline: { level: [2, 3], label: 'On this page' },
  },
})