import { centile, mediane } from './nombres.ts'
import type { Pilote } from './pilote.ts'
import { type Arrivee, rejouer } from './rejouer.ts'
import { central, tirer } from './tirages.ts'
import type { Plan } from './types.ts'

export const TIRAGES = 1000
export const GRAINE = 2025

/** Place à l'arrivée. Entre deux pilotes qui n'ont pas couru le même nombre de tours, les pénalités ne changent rien. */
export function place(p: Pilote, { T, reste }: Arrivee): number {
  const n = p.fin
  const t = T[n]
  let devant = 0
  p.rivaux.forEach((j, i) => {
    if (!p.course.pilotes[j].classe) return
    const dernier = p.TT.slice(n + 1).every((l) => !Number.isFinite(l[i]))
    if (dernier ? p.TT[n][i] + p.restes[i] < t + reste : p.TT[n][i] < t) devant++
  })
  return 1 + devant
}

/** Temps gagné à l'arrivée sur la vraie course, pénalités comprises. */
export function gain(p: Pilote, { T, reste }: Arrivee): number {
  return p.T[p.fin] + p.reste - (T[p.fin] + reste)
}

export interface Resultat {
  /** Scénario sans aucun coup du sort. */
  central: { gain: number; place: number }
  /** Médiane et intervalle à 80 % du gain, en secondes. */
  gain: { bas: number; mediane: number; haut: number }
  /** Part des simulations où il finit à chaque place. */
  places: Map<number, number>
}

export function simuler(p: Pilote, plan: Plan, tirages = TIRAGES, graine = GRAINE): Resultat {
  const milieu = rejouer(p, plan, central(p.course.par, p.rivaux.length))
  const fins = tirer(p.course, p.rivaux.length, tirages, graine).map((t) => rejouer(p, plan, t))
  const gains = fins.map((a) => gain(p, a))
  const places = new Map<number, number>()
  for (const a of fins) {
    const r = place(p, a)
    places.set(r, (places.get(r) ?? 0) + 1 / tirages)
  }
  return {
    central: { gain: gain(p, milieu), place: place(p, milieu) },
    gain: { bas: centile(gains, 10), mediane: mediane(gains), haut: centile(gains, 90) },
    places: new Map([...places].sort((a, b) => a[0] - b[0])),
  }
}
