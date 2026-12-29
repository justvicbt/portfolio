import type { FichierCourse, FichierPilote } from './moteur/index.ts'
import { mediane } from './moteur/nombres.ts'

const VOISINS = 4

/** Heures à la fin de chaque tour ; la ligne 0 est le départ, NaN si les premiers tours manquent. */
export function heures(p: FichierPilote): Float64Array {
  return Float64Array.from([p.passages[0] == null ? NaN : 0, ...p.passages.map((t) => t ?? NaN)])
}

export const trouverCoequipier = ({ pilotes }: FichierCourse, code: string) =>
  pilotes.find((p) => p.code !== code && p.ecurie === pilotes.find((q) => q.code === code)!.ecurie)

/** Safety car, VSC ou drapeau rouge. */
export type Neutre = 'S' | 'V' | 'R'

/** Tours d'entrée aux stands, d'après les passages relevés. */
export function passages(p: FichierPilote): Set<number> {
  const out = new Set<number>()
  for (let n = 1; n <= p.stands.length; n++) if (p.stands[n - 1] === '1' && p.stands[n] === '1' && !out.has(n - 1)) out.add(n)
  return out
}

/**
 * Tours où l'écart entre deux pilotes se lit sans leurs arrêts : autant d'arrêts finis des deux côtés et aucun en cours, ou plus
 * aucun arrêt à venir. Le reste du temps, l'écart contient un arrêt que l'autre n'a pas encore fait.
 */
export function comparables(arretsA: Iterable<number>, arretsB: Iterable<number>, tours: number): boolean[] {
  const [a, b] = [[...arretsA], [...arretsB]]
  const dernier = Math.max(...a, ...b, 0)
  const finis = (v: number[], n: number) => v.filter((e) => e < n).length
  return Array.from({ length: tours + 1 }, (_, n) => n > dernier || (finis(a, n) === finis(b, n) && a.includes(n) === b.includes(n)))
}

/** Ce qui sépare « Vous » du vrai pilote : des secondes d'avance, ou les arrêts que le vrai a faits en plus. */
export type EcartVous = { avance: number } | { arrets: number }

/**
 * L'écart entre « Vous » et le vrai pilote à l'instant u, compté en tours du vrai pilote ; null s'il ne se lit pas : drapeau rouge,
 * plus d'un tour d'écart, un arrêt en cours. Entre deux passages sur la ligne, il glisse de l'un à l'autre.
 */
export function suivreEcart(reel: { T: Float64Array; arrets: number[] }, vous: { T: Float64Array; arrets: number[] }, etat: string): (u: number) => EcartVous | null {
  const fin = reel.T.length - 1
  const ok = comparables(vous.arrets, reel.arrets, fin)
  const ecarts = reel.T.map((t, n) => t - (vous.T[n] ?? NaN))
  const tour = mediane(reel.T.map((t, n) => t - (reel.T[n - 1] ?? NaN)))
  const faits = (arrets: number[], n: number) => arrets.filter((e) => e <= n).length
  return (u) => {
    const [n, suivant] = [Math.min(Math.floor(u), fin), Math.min(Math.ceil(u), fin)]
    if (etat[Math.max(suivant, 1) - 1] === 'R') return null
    if (!ok[n]) {
      const arrets = faits(reel.arrets, n) - faits(vous.arrets, n)
      return arrets ? { arrets } : null
    }
    const avance = ecarts[n] + (u - n) * ((ok[suivant] ? ecarts[suivant] : ecarts[n]) - ecarts[n])
    return Math.abs(avance) < tour ? { avance } : null
  }
}

/** De quoi placer une voiture à toute heure. */
export interface Voiture {
  T: Float64Array
  /** Secondes où elle roule vraiment dans le tour n ; le reste se passe aux stands. */
  roule: Float64Array
  entrees: Set<number>
}

export function voiture(T: Float64Array, entrees: Set<number>, etat: string): Voiture {
  const duree = T.map((t, n) => (n ? t - T[n - 1] : NaN))
  const arretee = (n: number) => entrees.has(n) || entrees.has(n - 1) || etat[n - 1] === 'R'
  const libres = duree.map((d, n) => (arretee(n) ? NaN : d))
  const normal = mediane(libres)
  const roule = duree.map((d, n) => {
    if (!arretee(n)) return d
    const proche = mediane(libres.slice(Math.max(n - VOISINS, 0), n + VOISINS + 1))
    return Math.min(d, [proche, normal].find(Number.isFinite) ?? d)
  })
  return { T, roule, entrees }
}

/** Le tour en cours à l'heure t. */
export function tourA(T: Float64Array, t: number): number {
  let n = 1
  while (n < T.length && !(T[n] >= t)) n++
  return n
}

/** En dessous de cette part de voitures en piste, le peloton est aux stands. */
const EN_PISTE = 0.5

/**
 * Où ouvrir la course : au plus près du tour souhaité, là où le pilote roule, sans drapeau rouge, et le peloton aussi. Derrière la
 * safety car, tout le monde passe parfois par la voie des stands.
 */
export function tourDeDepart(souhaite: number, premier: number, pilote: Voiture, etat: string, autres: Voiture[]): number {
  const fin = pilote.T.length - 1
  const bon = (n: number) => {
    const t = pilote.T[n]
    if (!Number.isFinite(t) || etat[n - 1] === 'R' || etat[n] === 'R' || situer(pilote, t)?.auxStands !== false) return false
    const vus = autres.flatMap((v) => situer(v, t) ?? [])
    return vus.filter((v) => !v.auxStands).length >= EN_PISTE * vus.length
  }
  const depart = Math.max(Math.min(souhaite, fin), premier)
  for (let n = depart; n <= fin; n++) if (bon(n)) return n
  for (let n = depart - 1; n > premier; n--) if (bon(n)) return n
  return depart
}

/** Fraction du tour parcourue à l'heure t ; null si la voiture n'est pas en course. */
export function situer({ T, roule, entrees }: Voiture, t: number): { fraction: number; auxStands: boolean } | null {
  const n = tourA(T, t)
  if (n >= T.length || !(T[n - 1] <= t)) return null
  const ecoule = t - T[n - 1]
  const attente = T[n] - T[n - 1] - roule[n]
  const sortie = entrees.has(n - 1)
  const avance = sortie ? ecoule - attente : ecoule
  return { fraction: Math.min(Math.max(avance / roule[n], 0), 1), auxStands: attente > 0 && (avance < 0 || avance > roule[n]) }
}
