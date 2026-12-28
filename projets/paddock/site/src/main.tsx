import { StrictMode, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App.tsx'
import { estRejouer } from './adresse.ts'
import './style.css'

// Seul l'écran Rejouer pèse sur la première visite ; les autres pages se chargent quand on les ouvre.
const PAGES: Record<string, React.ComponentType> = {
  '/courses': lazy(() => import('./Courses.tsx')),
  '/fiabilite': lazy(() => import('./Fiabilite.tsx')),
  '/methode': lazy(() => import('./Methode.tsx')),
}
const Introuvable = lazy(() => import('./Introuvable.tsx'))        // Vercel sert 404.html, copie d'index.html, avec le code 404
const Page = PAGES[location.pathname.replace(/\/$/, '')] ?? (estRejouer(location.pathname) ? App : Introuvable)
createRoot(document.getElementById('racine')!).render(<StrictMode><Suspense><Page /></Suspense></StrictMode>)
