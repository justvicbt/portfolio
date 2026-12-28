import type { Pilote } from './pilote.ts'

/**
 * Pénalités en temps : purgées au premier changement de pneus fini après la sanction, hors drapeau rouge, sinon ajoutées au
 * temps final. Le vrai tour d'un arrêt gardé contient déjà la vraie purge : seul l'écart avec la purge rejouée s'ajoute.
 */
export class Purges {
  private readonly p: Pilote
  /** Tour où chaque pénalité est purgée ; null : elle s'ajoute au temps final. */
  readonly tours: (number | null)[]
  /** Secondes purgées à chaque arrêt déjà rejoué. */
  readonly faites = new Map<number, number>()

  constructor(p: Pilote, premier: number) {
    this.p = p
    this.tours = p.purgesReelles.map((e) => (e !== null && e < premier ? e : null))
    for (const e of p.entrees) if (e < premier) this.faites.set(e, p.purges.get(e) ?? 0)
  }

  /** Arrêt du tour e, fini à cette heure avant pénalité. */
  purger(e: number, heure: number): void {
    let secondes = 0
    this.p.penalites.forEach(([sanction, s], i) => {
      if (this.tours[i] !== null || heure <= sanction || this.p.etat[e] === 'R') return
      this.tours[i] = e
      secondes += s
    })
    this.faites.set(e, secondes)
  }

  /** Secondes à ajouter au tour n, d'entrée ou de sortie, hors file. */
  surcout(n: number, gardes: Set<number>): number {
    const { partEntree } = this.p.course.par
    const cout = (e: number, part: number) => {
      const reelle = this.p.etat[n] === 'V' || gardes.has(e) ? (this.p.purges.get(e) ?? 0) : 0
      return part * (this.faites.get(e) ?? 0) - part * reelle
    }
    return cout(n, partEntree) + cout(n - 1, 1 - partEntree)
  }

  reste(): number {
    return this.p.penalites.reduce((s, [, secondes], i) => s + (this.tours[i] === null ? secondes : 0), 0)
  }
}
