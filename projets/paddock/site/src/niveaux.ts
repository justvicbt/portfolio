import type { Index } from './donnees.ts'

export type Niveau = Index['courses'][number]['niveau']

/** Forme de chaque niveau de confiance, du meilleur au moins bon. Leur nom et leur sens dépendent de la langue. */
export const NIVEAUX: Record<Niveau, string> = { solide: '●', fragile: '◐', indisponible: '○' }
