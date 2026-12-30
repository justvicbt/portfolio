/** Les nombres des pages Fiabilité et Méthode, écrits en français. */
import { nombres } from './nombres.ts'

export const LIE = '\u00a0'
export const { entier, decimal, signe } = nombres('fr-FR')
export const pourCent = (part: number, ecrire = entier) => `${ecrire(100 * part)}${LIE}%`

const LETTRES = ['zéro', 'un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix', 'onze', 'douze', 'treize', 'quatorze', 'quinze']
export const enLettres = (n: number) => LETTRES[n] ?? entier(n)
