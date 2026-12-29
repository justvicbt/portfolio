import { t } from './langue.ts'
import { nombre } from './textes.ts'

/** Ce que la page Fiabilité lit dans public/fiabilite.json, écrit par python -m paddock exporter. */
export interface Condition {
  condition: 'C1' | 'C2' | 'C3' | 'C4'
  cas: number
  valeur: number
  bas_95: number
  haut_95: number
  /** Absent des chiffres cumulés, publiés sans verdict. */
  resultat?: string
}

interface Situation { situation: string; cas: number; couverture: number; bas_95: number; haut_95: number }

export interface Fiabilite {
  regles: { horizon: number; intervalle: number; couverture: [min: number, max: number]; marge_places: number }
  version_1: { saisons: number[]; conditions: Condition[] }
  validation: {
    saisons: number[]
    conditions: Record<'1' | '2', Condition[]>
    choix: { v2_moins_v1_s: number; bas_95: number; haut_95: number }
    mesures: { horizon: number; prevision: string; unite: string; mesure: string; valeur: number; bas_95: number; haut_95: number }[]
    situations: Situation[]
    sans_spa_2023: Condition[]
    courses: { course: string; nom: string; annee: number; cas: number; couverture: number; arrives_plus_tot: number; arrives_plus_tard: number }[]
    pires_cas: { annee: number; course: string; nom: string; tour_entree: number; erreur_s: number; type: string; cause: string }[]
  }
  reglage: { saisons: number[]; derniere_saison: Situation[] }
  /** Le même test sur la saison en cours : cumul sans verdict, puis un verdict unique. Vides tant qu'il n'y a pas assez de courses ou de cas. */
  confirmation: { saison: number; cas_minimum: number; courses_minimum: number; cas: number; courses: number; cumul: Condition[]; verdict: Condition[] }
}

/** Chiffres après la virgule quand un dixième ne suffit pas. */
export const CENTIEMES = 2

export const lire = (conditions: Condition[], c: Condition['condition']) => conditions.find((x) => x.condition === c)!
export const passe = ({ resultat }: Condition) => resultat === 'remplie' || resultat === 'apport démontré'

/** 0,77 donne « 77 », ou « 74,97 » avec deux chiffres. */
export const cent = (x: number, chiffres = 0): string => nombre(x * 100, chiffres)
export const enPourcent = (x: number, chiffres = 0): string => t.pourCent(cent(x, chiffres))

/** Avec son signe : « −8,4 », ou « −0,06 » avec deux chiffres. */
export const ecart = (x: number, chiffres = 1): string => `${x < 0 ? '−' : '+'}${nombre(Math.abs(x), chiffres)}`

/** Une condition mesurée, dans son unité. places : le mot de la langue. */
export const mesurer = (c: Condition, x: number, places: string): string =>
  c.condition === 'C2' ? enPourcent(x, Math.abs(x - 0.75) < 0.005 ? 2 : 0) : `${ecart(x)}\u00a0${c.condition === 'C3' ? places : 's'}`

/** Cas dans l'intervalle, et cas qu'il aurait fallu. */
export const compter = (c: Condition, seuil: number) => ({ dedans: Math.round(c.valeur * c.cas), requis: Math.ceil(seuil * c.cas) })
