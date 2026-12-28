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

const LIE = '\u00a0'
const cent = (x: number, chiffres: number) => (x * 100).toLocaleString('fr-FR', { minimumFractionDigits: chiffres, maximumFractionDigits: chiffres })
export const enPourcent = (x: number, chiffres = 0) => `${cent(x, chiffres)}${LIE}%`
/** « de 73 à 81 % » */
export const entre = (a: number, b: number, chiffres = 0) => `de ${cent(a, chiffres)} à ${cent(b, chiffres)}${LIE}%`

/** Avec son signe : « −8,4 », ou « −0,06 » avec deux chiffres. */
export const ecart = (x: number, chiffres = 1) =>
  `${x < 0 ? '−' : '+'}${Math.abs(x).toLocaleString('fr-FR', { minimumFractionDigits: chiffres, maximumFractionDigits: chiffres })}`

/** Une condition mesurée, dans son unité. */
export const mesurer = (c: Condition, x: number) =>
  c.condition === 'C2' ? enPourcent(x, Math.abs(x - 0.75) < 0.005 ? 2 : 0) : `${ecart(x)}${LIE}${c.condition === 'C3' ? 'place' : 's'}`

/** Cas dans l'intervalle, et cas qu'il aurait fallu. */
export const compter = (c: Condition, seuil: number) => ({ dedans: Math.round(c.valeur * c.cas), requis: Math.ceil(seuil * c.cas) })
