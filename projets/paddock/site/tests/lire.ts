import { readFileSync, readdirSync } from 'node:fs'
import publication from '../publication.json' with { type: 'json' }
import type { FichierCourse, Hasard, Plan } from '../src/moteur/index.ts'

const lire = (chemin: string) => JSON.parse(readFileSync(new URL(chemin, import.meta.url), 'utf8'))

export const fichiers = readdirSync(new URL('../public/donnees/', import.meta.url)).filter((f) => f !== 'index.json').sort()
export const fichierCourse = (nom: string): FichierCourse => lire(`../public/donnees/${nom}.json`)
/** Avec une sélection dans publication.json, les tests d'une course absente sont sautés et les comptes minimaux ne valent plus. */
export const toutes = (publication.courses as string | string[]) === 'toutes'
export const absente = (...noms: string[]) => !noms.every((n) => fichiers.includes(`${n}.json`))
export const schema = () => lire('../schemas/course.json')

interface Scenario {
  course: string
  pilote: string
  plan: Plan
  normal: boolean
  situations: string[]
}

/** Un scénario calculé par Python : d'abord le scénario central, puis un résultat par tirage. */
export interface Cas extends Scenario {
  tirages: Hasard[]
  attendus: { passages: number[]; reste: number; tours: number; place: number }[]
}

export type Mesure = 'bas' | 'mediane' | 'haut' | 'place' | 'change'

/** 1 000 tirages de Python, refaits avec plusieurs graines. */
export type Distribution = Scenario & { graines: number; tirages: number } & Record<Mesure, { moyenne: number; ecart_type: number }>

export const parite = (): Cas[] => lire('./parite.json')
export const distributions = (): Distribution[] => lire('./distributions.json')
export const nommer = (s: Scenario) => `${s.course} ${s.pilote} ${s.plan.map((t) => `${t[1]}${t[0]}`).join('-')} (${s.situations.join(', ')})`
