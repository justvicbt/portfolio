import { t } from './langue.ts'
import type { Gomme, Resultat } from './moteur/index.ts'
import type { EcartVous } from './piste.ts'

export const FORMES: Record<Gomme, string> = { S: '▲', M: '●', H: '■', I: '◆', W: '▼' }

const FORMATS: Record<string, Intl.NumberFormat> = {}
/** chiffres : combien après la virgule. */
export const nombre = (x: number, chiffres: number): string =>
  (FORMATS[`${t.locale} ${chiffres}`] ??= new Intl.NumberFormat(t.locale, { minimumFractionDigits: chiffres, maximumFractionDigits: chiffres })).format(x)
export const decimal = (x: number): string => nombre(x, 1)
export const entier = (n: number): string => nombre(n, 0)
/** Avec son signe : « +4,2 », « −0,1 ». */
export const signe = (x: number): string => (Math.abs(x) < 0.05 ? decimal(0) : `${x > 0 ? '+' : '−'}${decimal(Math.abs(x))}`)
/** L'espace insécable garde un nombre et son unité sur la même ligne. */
export const secondes = (x: number): string => `${decimal(x)}\u00a0s`

export function pourcent(part: number): string {
  if (part > 0 && part < 0.005) return `${t.moinsDe} ${t.pourCent('1')}`
  if (part < 1 && part > 0.995) return `${t.plusDe} ${t.pourCent('99')}`
  return t.pourCent(String(Math.round(part * 100)))
}

/** OpenF1 écrit les noms sans accent. */
const ACCENTS: Record<string, string> = { Hulkenberg: 'Hülkenberg', Perez: 'Pérez', Camara: 'Câmara' }

/** « Lando NORRIS » donne « Norris ». */
export function famille(nom: string | null, code: string): string {
  const mots = nom?.split(' ').filter((m) => m.length > 1 && m === m.toUpperCase()) ?? []
  const lu = mots.map((m) => m[0] + m.slice(1).toLowerCase()).join(' ')
  return ACCENTS[lu] ?? (lu || code)
}

/** Remplace les codes des pilotes par leur nom : « décalé par BOR » donne « décalé par Bortoleto ». */
export const sansCodes = (texte: string, pilotes: { code: string; nom: string | null }[]): string =>
  texte.replace(/\b[A-Z]{3}\b/g, (c) => famille(pilotes.find((p) => p.code === c)?.nom ?? null, c))

export const majuscule = (texte: string): string => texte[0].toUpperCase() + texte.slice(1)

/** Part des simulations où il finit mieux, pareil ou moins bien que dans la vraie course. */
export function issues(r: Pick<Resultat, 'places'>, reelle: number) {
  const part = (f: (place: number) => boolean) => [...r.places].reduce((s, [place, p]) => s + (f(place) ? p : 0), 0)
  return { mieux: part((n) => n < reelle), pareil: part((n) => n === reelle), moins: part((n) => n > reelle) }
}

/** En dessous, une issue n'est pas citée. */
const PART_CITEE = 0.01
/** À partir de là, garder sa place est la réponse. */
const PART_GARDE = 0.9

/**
 * La réponse, en une phrase, toujours avec les deux côtés. reelle : sa place dans la vraie course. Ce qui est dit se décide ici, une
 * seule fois ; chaque langue ne donne que ses mots.
 */
export function phrase(nom: string, r: Pick<Resultat, 'places'>, reelle: number): string {
  const p = t.phrase
  const { mieux, pareil, moins } = issues(r, reelle)
  const garde = pareil >= PART_GARDE
  const dire = (verbe: string, part: number, suite: string) => `${p.debut(nom)} ${p.dans(verbe, pourcent(part))}${suite}.`
  /** « , et … dans 4 % », ou rien si la part ne se cite pas. */
  const suite = (part: number, verbe: string) => (part >= PART_CITEE ? p.et(verbe, pourcent(part)) : '')
  if (reelle === 1) {
    return garde ? dire(p.garderLa1re, pareil, suite(moins, p.lAvoirPerdue)) : dire(p.perdreLa1re, moins, suite(pareil, p.lAvoirGardee))
  }
  if (garde) {
    const deux = mieux >= PART_CITEE && moins >= PART_CITEE
    return dire(p.garder(reelle), pareil, deux ? p.lesDeux(pourcent(mieux), pourcent(moins)) : suite(mieux, p.mieux) || suite(moins, p.moinsBien))
  }
  if (moins < PART_CITEE) return dire(p.mieuxQue(reelle), mieux, suite(pareil, p.garderSaPlace))
  if (mieux < PART_CITEE) return dire(p.moinsBienQue(reelle), moins, suite(pareil, p.garderSaPlace))
  return dire(p.mieuxQue(reelle), mieux, p.et(p.moinsBienCourt, pourcent(moins)))
}

/** Le tour perdu ou repris, quand c'est le cas de la majorité des simulations. */
export const phraseRetard = (nom: string, { gain, retard }: Pick<Resultat, 'gain' | 'retard'>): string | null =>
  (gain ? null : t.phrase.retard(nom, retard.simule, retard.reel, pourcent(retard.part)))

/** En dessous, les deux voitures sont à la même hauteur. */
const A_HAUTEUR_S = 0.3

/** Où en est « Vous » face au vrai pilote ; vide si l'écart ne se lit pas. */
export function phraseEcart(nom: string, e: EcartVous | null): string {
  if (!e) return ''
  if ('arrets' in e) return t.phrase.arrets(nom, Math.abs(e.arrets), e.arrets > 0)
  const s = Math.abs(e.avance)
  return s < A_HAUTEUR_S ? t.phrase.aHauteur(nom) : t.phrase.avance(nom, secondes(s), e.avance > 0)
}

/** Noir ou blanc : ce qui se lit le mieux sur cette couleur (rapport de contraste de WCAG). */
export function encreSur(couleur: string): { encre: '#000' | '#fff'; contraste: number } {
  const [r, v, b] = [0, 2, 4].map((i) => {
    const c = parseInt(couleur.slice(i, i + 2), 16) / 255
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
  })
  const lumiere = 0.2126 * r + 0.7152 * v + 0.0722 * b
  const [noir, blanc] = [(lumiere + 0.05) / 0.05, 1.05 / (lumiere + 0.05)]
  return noir >= blanc ? { encre: '#000', contraste: noir } : { encre: '#fff', contraste: blanc }
}

/** Arrondit des parts au dixième sans changer leur somme arrondie : ce qui est affiché s'additionne. */
export function arrondirEnsemble(parts: number[]): number[] {
  const dixiemes = parts.map((x) => x * 10)
  const bas = dixiemes.map(Math.floor)
  const manque = Math.round(dixiemes.reduce((s, x) => s + x, 0)) - bas.reduce((s, x) => s + x, 0)
  const ordre = [...dixiemes.keys()].sort((i, j) => dixiemes[j] - bas[j] - (dixiemes[i] - bas[i]))
  ordre.slice(0, manque).forEach((i) => bas[i]++)
  return bas.map((x) => x / 10)
}
