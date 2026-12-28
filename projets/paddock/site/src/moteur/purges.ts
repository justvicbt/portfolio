import type { Pilote } from './pilote.ts'

/**
 * Pénalités en temps : purgées au premier changement de pneus fini après la sanction, hors drapeau rouge, sinon ajoutées au
 * temps final. Le vrai tour d'un arrêt gardé contient déjà la vraie purge : seul l'écart avec la purge rejouée s'ajoute.
 */
export class Purges {
  private readonly p: Pilote
  private readonly dues: boolean[]
  /** Secondes purgées à chaque arrêt déjà rejoué. */
  readonly faites = new Map<number, number>()

  constructor(p: Pilote, premier: number) {
    this.p = p
    this.dues = p.purgesReelles.map((e) => e === null || e >= premier)
    for (const e of p.entrees) if (e < premier) this.faites.set(e, p.purges.get(e) ?? 0)
  }

  /** Arrêt du tour e, fini à cette heure avant pénalité. */
  purger(e: number, heure: number): void {
    let secondes = 0
    this.p.penalites.forEach(([sanction, s], i) => {
      if (!this.dues[i] || heure <= sanction || this.p.etat[e] === 'R') return
      this.dues[i] = false
      secondes += s
    })
    this.faites.set(e, secondes)
  }

  /** Secondes à ajouter au tour n, d'entrée ou de sortie, hors file. */
  surcout(n: number, entrees: Set<number>): number {
    const { partEntree } = this.p.course.par
    const cout = (e: number, part: number) => {
      const reelle = this.p.etat[n] === 'V' || entrees.has(e) ? (this.p.purges.get(e) ?? 0) : 0
      return part * (this.faites.get(e) ?? 0) - part * reelle
    }
    return cout(n, partEntree) + cout(n - 1, 1 - partEntree)
  }

  reste(): number {
    return this.p.penalites.reduce((s, [, secondes], i) => s + (this.dues[i] ? secondes : 0), 0)
  }
}
