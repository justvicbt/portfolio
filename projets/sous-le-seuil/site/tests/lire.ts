import { readFileSync } from 'node:fs'
import type { Mesures } from '../src/mesures.ts'
import { type Fichier, type Reglage, lire } from '../src/moteur/index.ts'

const json = (chemin: string) => JSON.parse(readFileSync(new URL(chemin, import.meta.url), 'utf8'))

export const fichier: Fichier = json('../public/donnees/reglages.json')
export const donnees = lire(fichier)
export const mesures: Mesures = json('../public/donnees/mesures.json')
export const texteDe = (chemin: string) => readFileSync(new URL(`../${chemin}`, import.meta.url), 'utf8')
/** Calculé par Python depuis les valeurs brutes de la base, sans passer par le fichier du site. */
export const parite: Record<'dossiers' | 'utiles' | 'reseaux', number[]> = json('./parite.json')

const CRANS = Array.from({ length: 13 }, (_, i) => i)
export const reglages: Reglage[] = CRANS.flatMap((m) => CRANS.flatMap((d) => CRANS.flatMap((c) => CRANS.map((p): Reglage => [m, d, c, p]))))

/** Un réglage écrit avec ses seuils. null : désactivé. */
export const avec = (...seuils: (number | null)[]): Reglage => seuils.map((s, i) => {
  const cran = s === null ? 12 : donnees.crans[i].indexOf(s)
  if (cran < 0) throw new Error(`${s} n'est pas un cran du scénario ${i}`)
  return cran
}) as unknown as Reglage

/** Le même fichier où chaque nombre a changé. Les petits restent petits : ils s'écrivent en lettres.
 *  Les grands grandissent plus vite que les moyens : les pourcentages changent aussi. */
export function fausser<V>(v: V): V {
  if (typeof v === 'number') return (!Number.isInteger(v) ? v * 1.7 + 0.13 : v <= 15 ? (v + 1) % 16 : Math.round(v ** 1.1) + 3) as V
  if (Array.isArray(v)) return v.map(fausser) as V
  return v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([cle, y]) => [cle, fausser(y)])) as V : v
}
