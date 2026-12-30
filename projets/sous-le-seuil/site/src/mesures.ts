/** Le contenu de mesures.json : des chiffres déjà publiés dans docs/, relus par `python -m seuil exporter`. */

interface Verdict {
  remplie: boolean
  /** Ce que j'annonçais dans le protocole. false : incertaine. */
  attendue: boolean
}
/** Une mesure et son intervalle, face à ce que la borne basse devait dépasser. */
export interface Ecart extends Verdict { seuil: number; mesure: number; de: number; a: number }
/** Deux mesures, à tenir entre deux bornes. */
export interface Volume extends Verdict { pour: number; min: number; max: number; mesures: number[] }

/** Le réglage face à Compte de passage seul, au même nombre de dossiers. */
export interface Schema {
  schema: string
  tentatives: number
  vues: number
  passage: number
  ecart: number
  de: number
  a: number
  demontre: boolean
}

export interface Mesures {
  niveau: number
  conditions: { C1: Ecart; C2: Ecart; C3: Volume; C4: Ecart }
  /** Part des réseaux que la première banque laissait attendre, et points que j'acceptais de perdre. */
  prevu: number
  perte: number
  /** Le réglage face à Compte de passage seul : tous les réseaux, puis les seules tentatives complètes. */
  total: { reseaux: number; vus: number; passage: number; ecart: number; de: number; a: number }
  completes: { ecart: number; de: number; a: number }
  schemas: Schema[]
  /** Celle du test, comparée à la première. */
  banque: { transactions: number; fois: number; ecart: number; exclus: number; volume: number[] }
  /** Dossiers utiles, dossiers : la première banque, puis les deux périodes du test. */
  utiles: [number, number][]
  etude: { relus: number; chances: number; collecte: number }
  donnees: {
    transactions: number
    blanchiment: number
    hors_tentative: number
    /** Après le 10 septembre : blanchiment, total. */
    queue: [number, number]
    devises: number
    listees: number
    hors_ach: number
    exclus: number
    /** Blanchiment hors tentative parti des comptes exclus, total. */
    parti_des_exclus: [number, number]
    /** Blanchiment hors tentative vu au test, total : une paire par période. */
    test_hors_tentative: [number, number][]
  }
}
