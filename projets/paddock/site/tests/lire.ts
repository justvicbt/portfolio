import { readFileSync, readdirSync } from 'node:fs'
import type { FichierCourse, Hasard, Plan } from '../src/moteur/index.ts'

const lire = (chemin: string) => JSON.parse(readFileSync(new URL(chemin, import.meta.url), 'utf8'))

export const fichiers = readdirSync(new URL('../public/courses/', import.meta.url)).filter((f) => f !== 'index.json').sort()
export const fichierCourse = (nom: string): FichierCourse => lire(`../public/courses/${nom}.json`)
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
