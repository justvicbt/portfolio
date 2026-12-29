import type { Textes } from './langues/fr.tsx'

/** Les textes de la langue affichée. L'adresse la choisit une fois, au chargement de la page : voir main.tsx. */
export let t: Textes
export const poser = (textes: Textes): void => {
  t = textes
}
