import type { Plugin } from 'vite'
import { defineConfig } from 'vitest/config'
import paquet from './package.json' with { type: 'json' }

/** L'adresse du site n'est écrite que dans package.json. L'aperçu d'un lien partagé la veut complète. */
const adresse: Plugin = {
  name: 'adresse-du-site',
  transformIndexHtml: { order: 'pre', handler: (html) => html.replaceAll('%SITE%', paquet.homepage) },
}

/** Le navigateur charge les textes de la langue en même temps que le script, sans attendre de l'avoir lu. */
const precharger: Plugin = {
  name: 'precharger-la-langue',
  apply: 'build',
  transformIndexHtml: {
    order: 'post',
    handler: (_, { path, bundle }) => {
      const langue = path === '/en.html' ? 'en' : 'fr'
      const textes = Object.values(bundle!).find((m) => m.type === 'chunk' && m.facadeModuleId?.endsWith(`/langues/${langue}.ts`))!
      return [{ tag: 'link', attrs: { rel: 'modulepreload', crossorigin: true, href: `/${textes.fileName}` }, injectTo: 'head' }]
    },
  },
}

export default defineConfig({
  plugins: [adresse, precharger],
  build: { target: 'es2023', rolldownOptions: { input: ['index.html', 'en.html'] } },
  test: { include: ['tests/**/*.test.{ts,tsx}'] },
})
