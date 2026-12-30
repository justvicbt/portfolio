import { type ComponentType, type ReactNode, StrictMode, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App.tsx'
import { type Page, pageDe } from './adresse.ts'
import { Attente, Cadre } from './Cadre.tsx'
import { json } from './json.ts'
import { poser, t } from './langue.ts'
import { fr } from './langues/fr.ts'
import type { Mesures } from './mesures.ts'
import type { Fichier } from './moteur/index.ts'
import './style.css'

/** Une page qui attend son code, ses textes et ses chiffres. S'il en manque, elle le dit. */
const charger = (page: Page | undefined, lire: () => Promise<ReactNode>) => lazy(async () => {
  const contenu = await lire().catch((e) => {
    console.error(e)
    return <Attente page={page} erreur />
  })
  return { default: () => contenu }
})

// Seul l'écran Régler pèse sur la première visite.
const ECRANS: Record<Page, ComponentType> = {
  regler: App,
  fiabilite: charger('fiabilite', async () => {
    const [{ Fiabilite }, f, m] = await Promise.all([import('./Fiabilite.tsx'), t.fiabilite(), json<Mesures>('mesures')])
    return <Cadre page="fiabilite" titre={t.cadre.pages.fiabilite}><Fiabilite m={m} f={f} /></Cadre>
  }),
  methode: charger('methode', async () => {
    const [{ Methode }, x, m, r] = await Promise.all([import('./Methode.tsx'), t.methode(), json<Mesures>('mesures'), json<Fichier>('reglages')])
    return <Cadre page="methode" titre={t.cadre.pages.methode}><Methode m={m} fichier={r} x={x} /></Cadre>
  }),
}
const Introuvable = charger(undefined, async () => {
  const { Introuvable: Contenu } = await import('./Introuvable.tsx')
  return <Cadre titre={t.introuvable.onglet}><Contenu /></Cadre>
})

poser(fr)
const page = pageDe(location.pathname)
const Ici = page ? ECRANS[page] : Introuvable
createRoot(document.getElementById('racine')!).render(<StrictMode><Suspense fallback={<Attente page={page ?? undefined} />}><Ici /></Suspense></StrictMode>)
