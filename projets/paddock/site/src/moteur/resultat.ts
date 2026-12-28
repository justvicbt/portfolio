import { centile, mediane } from './nombres.ts'
import type { Pilote } from './pilote.ts'
import { suivreRates } from './rates.ts'
import { type Arrivee, type Causes, rejouer, sansCause } from './rejouer.ts'
import { central, tirer } from './tirages.ts'
import type { Plan } from './types.ts'

export const TIRAGES = 1000
export const GRAINE = 2025

/**
 * Tours bouclés. La course d'un pilote s'arrête à son premier passage sur la ligne après l'arrivée du premier : trop lent, il
 * perd un tour ; assez rapide, il en court un de plus que dans la vraie course (fin + 1).
 */
export function toursCourus(p: Pilote, T: Float64Array): number {
  const n = T.findIndex((t) => t >= p.tete[p.course.tours])
  return n > 0 ? n : Math.min(p.fin + 1, p.course.tours)
}

/** Place à l'arrivée : le plus de tours, puis le temps, pénalités comprises entre pilotes du même tour. */
export function place(p: Pilote, { T, reste }: Arrivee): number {
  const tours = toursCourus(p, T)
  const n = Math.min(tours, p.fin)
  let devant = 0
  p.rivaux.forEach((j, i) => {
    if (!p.course.pilotes[j].classe) return
    const dernier = p.TT.findLastIndex((l) => Number.isFinite(l[i]))
    if (dernier > n) devant += Number(p.TT[n][i] < T[n])
    else if (dernier === tours) devant += Number(p.TT[n][i] + p.restes[i] < T[n] + reste)
  })
  return 1 + devant
}

/** Temps gagné à l'arrivée sur la vraie course, pénalités comprises. N'a de sens qu'au même nombre de tours. */
export function gain(p: Pilote, { T, reste }: Arrivee): number {
  return p.T[p.fin] + p.reste - (T[p.fin] + reste)
}

export interface Resultat {
  /** Scénario sans aucun coup du sort. */
  central: { gain: number; place: number }
  /** Tours de retard sur le premier : dans la vraie course, le plus souvent, et part des simulations où ils diffèrent. */
  retard: { reel: number; simule: number; change: number }
  /**
   * Gain en secondes, sur les seules simulations au même nombre de tours : moyenne, médiane, intervalle à 80 % et causes, dont
   * la somme est la moyenne. null si la majorité n'a pas le même nombre de tours.
   */
  gain: { bas: number; mediane: number; haut: number; moyenne: number; causes: Causes } | null
  /** Part des simulations où il finit à chaque place. */
  places: Map<number, number>
  /** Heures de la simulation du milieu, celle dont le temps final est médian. */
  milieu: Float64Array
  /** Heures entre lesquelles passent 80 % des simulations, à chaque tour. */
  bande: { bas: Float64Array; haut: Float64Array }
}

export function simuler(p: Pilote, plan: Plan, { tirages = TIRAGES, graine = GRAINE, normal = false } = {}): Resultat {
  const rates = suivreRates(p, plan, normal)
  const centre = rejouer(p, plan, central(p.course.par, p.rivaux.length), { rates })
  const fins = tirer(p.course, p.rivaux.length, tirages, graine).map((tirage) => {
    const causes = sansCause()
    const a = rejouer(p, plan, tirage, { rates, causes })
    return { ...a, causes, tours: toursCourus(p, a.T), place: place(p, a), gain: gain(p, a) }
  })
  const compter = (valeurs: number[]) => {
    const parts = new Map<number, number>()
    for (const v of valeurs) parts.set(v, (parts.get(v) ?? 0) + 1 / tirages)
    return new Map([...parts].sort((a, b) => a[0] - b[0]))
  }
  const memes = fins.filter((a) => a.tours === p.fin)
  const change = 1 - memes.length / tirages
  const frequent = [...compter(fins.map((a) => a.tours))].reduce((a, b) => (b[1] > a[1] ? b : a))[0]
  const tours = change > 0.5 ? frequent : p.fin
  const milieu = fins.filter((a) => a.tours === tours).sort((a, b) => b.gain - a.gain)
  const gains = memes.map((a) => a.gain)
  const moyenne = (f: (a: (typeof fins)[number]) => number) => memes.reduce((s, a) => s + f(a), 0) / memes.length
  const cles = Object.keys(sansCause()) as (keyof Causes)[]
  const T = milieu[milieu.length >> 1].T.slice(0, tours + 1)
  const quantile = (q: number) => Float64Array.from(p.T.slice(0, p.fin + 1), (_, n) => (n ? centile(fins.map((a) => a.T[n]), q) : NaN))
  return {
    central: { gain: gain(p, centre), place: place(p, centre) },
    retard: { reel: p.course.tours - p.fin, simule: p.course.tours - tours, change },
    gain: change > 0.5 ? null : {
      bas: centile(gains, 10), mediane: mediane(gains), haut: centile(gains, 90), moyenne: moyenne((a) => a.gain),
      causes: Object.fromEntries(cles.map((c) => [c, moyenne((a) => a.causes[c])])) as unknown as Causes,
    },
    places: compter(fins.map((a) => a.place)),
    milieu: T,
    bande: { bas: quantile(10), haut: quantile(90) },
  }
}
