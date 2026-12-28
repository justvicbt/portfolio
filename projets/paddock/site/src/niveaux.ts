import type { Index } from './donnees.ts'

export type Niveau = Index['courses'][number]['niveau']

/** Ce que veut dire la confiance d'une course, sur les pages Courses et Fiabilité. */
export const NIVEAUX: Record<Niveau, { forme: string; sens: string }> = {
  solide: { forme: '●', sens: "l'usure des gommes que l'on peut choisir et la durée des arrêts sont bien mesurées." },
  fragile: { forme: '◐', sens: "une des mesures est incertaine, ou vient de l'autre saison. La course se rejoue quand même, avec une fourchette de résultats plus large." },
  indisponible: { forme: '○', sens: "il a plu, ou l'usure des pneus n'a pas pu être mesurée. Vous pouvez voir la vraie course, mais pas la rejouer." },
}
