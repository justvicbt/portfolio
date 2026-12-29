import type { Plugin } from 'vite'
import { defineConfig } from 'vitest/config'

/** Le navigateur charge les textes de la langue en même temps que le script, sans attendre de l'avoir lu. */
const precharger: Plugin = {
  name: 'precharger-la-langue',
  apply: 'build',
  transformIndexHtml: {
    order: 'post',
    handler: (_, { path, bundle }) => {
      const langue = path === '/en.html' ? 'en' : 'fr'
      const textes = Object.values(bundle!).find((m) => m.type === 'chunk' && m.facadeModuleId?.endsWith(`/langues/${langue}.tsx`))!
      return [{ tag: 'link', attrs: { rel: 'modulepreload', crossorigin: true, href: `/${textes.fileName}` }, injectTo: 'head' }]
    },
  },
}

export default defineConfig({
  plugins: [precharger],
  build: { target: 'es2023', rolldownOptions: { input: ['index.html', 'en.html'] } },
  test: { include: ['tests/**/*.test.{ts,tsx}'] },
})
