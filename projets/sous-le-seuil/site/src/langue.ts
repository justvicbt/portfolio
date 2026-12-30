import type { Textes } from './langues/fr.ts'

/** Les textes de la langue affichée, posés une fois au chargement : voir main.tsx. */
export let t: Textes
export const poser = (textes: Textes): void => {
  t = textes
}
