import { type ComponentType, StrictMode, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App.tsx'
import { langueDe, pageDe } from './adresse.ts'
import { poser, t } from './langue.ts'
import type { Textes } from './langues/fr.tsx'
import './style.css'

// Seul l'écran Rejouer pèse sur la première visite ; les autres pages, et leurs textes, se chargent quand on les ouvre.
const PAGES: Record<string, ComponentType> = {
  rejouer: App,
  courses: lazy(() => import('./Courses.tsx')),
  fiabilite: lazy(async () => {
    const [{ default: Fiabilite }, f] = await Promise.all([import('./Fiabilite.tsx'), t.fiabilite()])
    return { default: () => <Fiabilite d={f} /> }
  }),
  methode: lazy(async () => {
    const [{ default: Methode }, m] = await Promise.all([import('./Methode.tsx'), t.methode()])
    return { default: () => <Methode m={m} /> }
  }),
}
const Introuvable = lazy(() => import('./Introuvable.tsx'))        // Vercel sert 404.html, copie d'index.html, avec le code 404

function demarrer(textes: Textes) {
  poser(textes)
  document.documentElement.lang = textes.langue
  const page = pageDe(location.pathname)
  const Page = page ? PAGES[page] : Introuvable
  createRoot(document.getElementById('racine')!).render(<StrictMode><Suspense><Page /></Suspense></StrictMode>)
}
if (langueDe(location.pathname) === 'en') import('./langues/en.tsx').then(({ en }) => demarrer(en))
else import('./langues/fr.tsx').then(({ fr }) => demarrer(fr))
