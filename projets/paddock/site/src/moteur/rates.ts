import { arrets } from './course.ts'
import type { Pilote } from './pilote.ts'
import type { Plan } from './types.ts'

/** Ce que les vrais arrêts ratés changent au plan choisi. */
export interface Rates {
  /** Arrêts gardés à leur tour, mais refaits à la perte normale. */
  refaits: Set<number>
  /** Tour d'entrée choisi -> secondes perdues en plus. */
  ajouts: Map<number, number>
  /** Vrais arrêts supprimés, avec leur surcoût. */
  disparus: Map<number, number>
}

function* combinaisons<V>(valeurs: V[], k: number): Generator<V[]> {
  if (k === 0) yield []
  for (let i = 0; k > 0 && i <= valeurs.length - k; i++) {
    for (const suite of combinaisons(valeurs.slice(i + 1), k - 1)) yield [valeurs[i], ...suite]
  }
}

/** Vrai arrêt -> arrêt choisi. Même nombre d'arrêts : même rang. Sinon, dans l'ordre, au plus près. */
export function apparier(vrais: number[], choisis: number[]): Map<number, number> {
  const k = Math.min(vrais.length, choisis.length)
  let paires: [number, number][] = []
  let ecart = Infinity
  for (const v of combinaisons(vrais, k)) {
    for (const c of combinaisons(choisis, k)) {
      const d = v.reduce((s, x, i) => s + Math.abs(x - c[i]), 0)
      if (d >= ecart) continue
      ecart = d
      paires = v.map((x, i) => [x, c[i]])
    }
  }
  return new Map(paires)
}

/** Le surcoût d'un arrêt raté suit cet arrêt quand on le déplace. normal : on le retire, l'arrêt coûte la perte normale. */
export function suivreRates(p: Pilote, plan: Plan, normal = false): Rates {
  const choisis = arrets(plan)
  const paires = apparier([...p.entrees].sort((a, b) => a - b), choisis)
  const vrais = [...p.rates]
  const suivis = new Map(normal ? [] : vrais.flatMap(([e, s]) => (paires.has(e) ? [[paires.get(e)!, s] as const] : [])))
  return {
    refaits: new Set(vrais.filter(([e, s]) => choisis.includes(e) && suivis.get(e) !== s).map(([e]) => e)),
    // Sous drapeau rouge, la voiture est déjà arrêtée : un changement lent ne coûte rien.
    ajouts: new Map([...suivis].filter(([e, s]) => p.rates.get(e) !== s && p.etat[e] !== 'R')),
    disparus: new Map(vrais.filter(([e]) => !paires.has(e))),
  }
}
