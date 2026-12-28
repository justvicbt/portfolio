import { NEUTRE } from './course.ts'
import type { Pilote } from './pilote.ts'
import type { Tirage } from './tirages.ts'

const DUEL_S = 1.0
const ECART_BLOQUE_S = 0.5
const ECART_PASSE_S = 0.1

/** La chance de passer s'use tour après tour ; le rival cède quand la survie du duel tombe sous son nombre uniforme. */
export class Duels {
  private readonly p: Pilote
  private readonly tirage: Tirage
  private readonly survie: Float64Array
  private readonly duree: Int32Array

  constructor(p: Pilote, tirage: Tirage, premier: number) {
    this.p = p
    this.tirage = tirage
    this.survie = new Float64Array(p.rivaux.length).fill(1)
    this.duree = new Int32Array(p.rivaux.length)
    // Un duel déjà engagé au moment où la course diverge continue.
    for (let n = 2; n < premier; n++) {
      for (let i = 0; i < this.duree.length; i++) {
        const ecart = p.T[n - 1] - p.TT[n - 1][i]
        this.duree[i] = ecart > 0 && ecart < DUEL_S && !NEUTRE.includes(p.etat[n]) ? this.duree[i] + 1 : 0
      }
    }
  }

  oublier(): void {
    this.survie.fill(1)
    this.duree.fill(0)
  }

  /** Heure à la fin du tour n : libre, sauf rival qu'on ne passe pas ou qu'on passe de justesse. */
  jouer(n: number, t: number, libre: number, rythme: number): number {
    const { p, survie, duree } = this
    const [c0, cAvantage, cEcart, cDuree] = this.tirage.duel
    const avant = p.TT[n - 1]
    const apres = p.TT[n]
    const reelAvant = p.T[n - 1]
    const enjeux: number[] = []
    let mur = -1
    let ecartMur = Infinity
    let survieMur = 1
    for (let i = 0; i < avant.length; i++) {
      const ecart = t - avant[i]
      let proche = ecart > 0 && ecart < DUEL_S
      duree[i] = proche ? duree[i] + 1 : 0
      let croise = ecart > 0 && apres[i] > libre
      if (!proche && !croise) continue
      // La réalité a déjà répondu : passé, ou resté derrière à ce rythme.
      if (avant[i] < reelAvant) {
        if (apres[i] > p.T[n]) croise = false
        if (reelAvant - avant[i] < DUEL_S) proche = false
      }
      if ((!proche && !croise) || !Number.isFinite(apres[i]) || p.hors[n][i]) continue
      enjeux.push(i)
      const avantage = p.attendu[n][i] - rythme
      const z = c0 + cAvantage * (Number.isFinite(avantage) ? avantage : 0) + cEcart * Math.min(ecart, DUEL_S)
        + cDuree * Math.log(Math.max(duree[i], 1))
      const apresDuel = survie[i] / (1 + Math.exp(z))
      if (apresDuel >= this.tirage.hasard[i] && ecart < ecartMur) {
        mur = i
        ecartMur = ecart
        survieMur = apresDuel
      }
    }
    // Du plus proche au plus loin : on s'arrête au premier rival qui résiste.
    let heure = libre
    for (const i of enjeux) {
      if (t - avant[i] >= ecartMur) continue
      survie[i] = 1
      heure = Math.min(heure, apres[i] - ECART_PASSE_S)
    }
    if (mur < 0) return heure
    survie[mur] = survieMur
    return Math.max(heure, apres[mur] + ECART_BLOQUE_S)
  }
}
