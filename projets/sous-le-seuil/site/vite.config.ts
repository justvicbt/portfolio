import type { Plugin } from 'vite'
import { defineConfig } from 'vitest/config'
import paquet from './package.json' with { type: 'json' }

/** L'adresse du site n'est écrite que dans package.json. L'aperçu d'un lien partagé la veut complète. */
const adresse: Plugin = {
  name: 'adresse-du-site',
  transformIndexHtml: { order: 'pre', handler: (html) => html.replaceAll('%SITE%', paquet.homepage) },
}

export default defineConfig({
  plugins: [adresse],
  build: { target: 'es2023' },
  test: { include: ['tests/**/*.test.{ts,tsx}'] },
})
