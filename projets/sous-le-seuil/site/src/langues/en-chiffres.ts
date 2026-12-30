/** Les nombres des pages Fiabilité et Méthode, écrits en anglais. */
import { nombres } from './nombres.ts'

export const LIE = '\u00a0'
export const { entier, decimal, signe } = nombres('en-GB')
export const pourCent = (part: number, ecrire = entier) => `${ecrire(100 * part)}%`

const LETTRES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen']
export const enLettres = (n: number) => LETTRES[n] ?? entier(n)
/** Les pages de docs/ n'existent qu'en français. */
export const EN_FRANCAIS = '(in French)'
