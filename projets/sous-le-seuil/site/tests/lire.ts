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
