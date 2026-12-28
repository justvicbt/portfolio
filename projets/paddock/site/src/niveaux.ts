import type { Index } from './donnees.ts'

export type Niveau = Index['courses'][number]['niveau']

/** Ce que veut dire la confiance d'une course, sur les pages Courses et Fiabilité. */
export const NIVEAUX: Record<Niveau, { forme: string; sens: string }> = {
  solide: { forme: '●', sens: "l'usure de chaque gomme rejouable et la durée des arrêts sont bien mesurées." },
  fragile: { forme: '◐', sens: "une mesure est incertaine, ou reprise de l'autre saison. On peut rejouer, avec des intervalles plus larges." },
  indisponible: { forme: '○', sens: "il a plu, ou l'usure des pneus n'a pas pu être mesurée. La vraie course se consulte, mais ne se rejoue pas." },
}
