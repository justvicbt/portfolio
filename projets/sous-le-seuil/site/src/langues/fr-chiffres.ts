/** Les nombres des pages Fiabilité et Méthode, écrits en français. */

export const LIE = '\u00a0'
const formater = (options: Intl.NumberFormatOptions) => {
  const f = new Intl.NumberFormat('fr-FR', options)
  return (n: number) => f.format(n).replace('-', '−')
}
export const entier = formater({ maximumFractionDigits: 0 })
export const decimal = formater({ minimumFractionDigits: 1, maximumFractionDigits: 1 })
export const signe = formater({ minimumFractionDigits: 1, maximumFractionDigits: 1, signDisplay: 'exceptZero' })
export const pourCent = (part: number, ecrire = entier) => `${ecrire(100 * part)}${LIE}%`

const LETTRES = ['zéro', 'un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix', 'onze', 'douze', 'treize', 'quatorze', 'quinze']
export const enLettres = (n: number) => LETTRES[n] ?? entier(n)
export const majuscule = (texte: string) => texte[0].toUpperCase() + texte.slice(1)
