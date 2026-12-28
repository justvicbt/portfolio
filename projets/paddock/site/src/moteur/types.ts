/** Format d'un fichier de course, décrit par site/schemas/course.json. */

export type Gomme = 'S' | 'M' | 'H' | 'I' | 'W'

/** Premier tour du train, gomme, âge au premier tour. */
export type Train = [debut: number, gomme: Gomme | null, age: number]
export type Plan = Train[]

export interface FichierPilote {
  code: string
  nom: string | null
  ecurie: string | null
  couleur: string | null
  place: number | null
  classe: boolean
  ecart_classement: { calculee: number; cause: string | null } | null
  modifiable: boolean
  raison: string | null
  niveau: number | null
  passages: (number | null)[]
  etat_piste: string
  stands: string
  propres: string
  plan: Plan
  pneus: [debut: number, gomme: Gomme | null, age: number | null][]
  penalites: [heure: number, secondes: number][]
}

export interface FichierModele {
  gommes: Gomme[]
  moyenne: number[]
  estimes: number[]
  covariance: number[][]
  age_max: Partial<Record<Gomme, number>>
  tau: number
  sigma_file: number
  largeur: number
}

export interface FichierCourse {
  version: 1
  course: { saison: number; circuit: string; nom: string; tours: number; date: string; trains_min: number }
  confiance: { niveau: 'solide' | 'fragile' | 'indisponible'; raison: string | null }
  modele: FichierModele | null
  stands: { pertes: number[]; part_entree: number } | null
  saison: {
    air_sale: number
    ratio_sc: number
    ratio_vsc: number
    depassement: { moyenne: number[]; covariance: number[][] }
  } | null
  liberations: number[]
  pilotes: FichierPilote[]
  trace: [x: number, y: number, vitesse: number | null][]
  source: 'OpenF1'
}
