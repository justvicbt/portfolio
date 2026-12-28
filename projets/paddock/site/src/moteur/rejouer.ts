import { arrets } from './course.ts'
import { Duels } from './duels.ts'
import { traverser } from './file.ts'
import { arrondir } from './nombres.ts'
import { type Pilote, dansLeTrafic, numeroTrain, pneuAuTour } from './pilote.ts'
import { Purges } from './purges.ts'
import type { Tirage } from './tirages.ts'
import type { Plan } from './types.ts'

export interface Arrivee {
  /** Heure à la fin de chaque tour ; la ligne 0 est vide. */
  T: Float64Array
  /** Pénalités jamais purgées, à ajouter au temps final. */
  reste: number
}

/**
 * La course réelle d'un pilote, où seuls changent les effets de sa stratégie :
 * tour rejoué = tour de référence + (pneus choisis − vrais pneus) + air sale + arrêt + duels.
 * forcer : tout recalculer, même si le plan est le vrai.
 */
export function rejouer(p: Pilote, plan: Plan, tirage: Tirage, forcer = false): Arrivee {
  const { modele, airSale, partEntree, perteMediane, ratioVsc } = p.course.par
  const { gommes, moyenne } = modele
  const k = gommes.length
  const liste = arrets(plan)
  const entrees = new Set(liste)
  const T = p.T.slice(0, p.fin + 1)
  const premier = forcer ? 2 : premierEcart(p, plan, entrees)
  const purges = new Purges(p, premier)
  if (premier > p.fin) return { T, reste: purges.reste() }

  const stops = liste.map((e, i) => ({ e, perte: tirage.pertes[i + 1] }))
  const perteDe = new Map(stops.map(({ e, perte }) => [e, perte]))
  const duels = new Duels(p, tirage, premier)
  let t = T[premier - 1]
  for (let n = premier; n <= p.fin; n++) {
    const fenetre = p.fenetres.find((f) => f.debut <= n && n <= f.fin)
    if (fenetre) {
      const heures = traverser(p, tirage, fenetre, fenetre.debut === n ? t : p.T[fenetre.debut - 1], stops, purges)
      for (; n <= fenetre.fin; n++) T[n] = heures[n - fenetre.debut]
      n = fenetre.fin
      t = T[n]
      duels.oublier()
      continue
    }
    const vsc = p.etat[n] === 'V'
    const arret = entrees.has(n) || entrees.has(n - 1)
    const choisi = pneuAuTour(plan, n)
    const vrai = pneuAuTour(p.plan, n)
    const [i, i0] = [gommes.indexOf(choisi.gomme), gommes.indexOf(vrai.gomme)]
    const train = numeroTrain(plan, n)
    const alea = train !== numeroTrain(p.plan, n) || i !== i0 ? tirage.aleas[train] : 0
    let x: number
    if (vsc) {
      x = p.duree[n]       // chaque voiture subit une durée de VSC différente : on part de son propre tour
    } else {
      x = p.base[n] + (tirage.m[i] - tirage.m[i0] + tirage.m[k + i] * choisi.age - tirage.m[k + i0] * vrai.age) + alea
      if (!arret && dansLeTrafic(p.passages, t)) x += airSale
    }
    for (const [e, part] of [[n, partEntree], [n - 1, 1 - partEntree]]) {
      const garde = p.entrees.has(e)
      if (vsc && garde) {
        if (!entrees.has(e)) x -= perteMediane * part * ratioVsc
      } else if (entrees.has(e)) {
        x += garde ? (p.surcout.get(n) ?? NaN) : (perteDe.get(e) ?? NaN) * part * (vsc ? ratioVsc : 1)
      }
    }
    if (p.penalites.length) {
      if (entrees.has(n)) purges.purger(n, t + x)
      x += purges.surcout(n, entrees)
    }
    const libre = t + x
    t = arrondir(vsc || arret ? libre : duels.jouer(n, t, libre, p.niveau + moyenne[i] + moyenne[k + i] * choisi.age + alea))
    T[n] = t
  }
  return { T, reste: purges.reste() }
}

/** Premier tour où le plan choisi s'écarte du vrai ; après l'arrivée s'il n'y en a pas. */
function premierEcart(p: Pilote, plan: Plan, entrees: Set<number>): number {
  for (let n = 2; n <= p.fin; n++) {
    const [a, b] = [pneuAuTour(plan, n), pneuAuTour(p.plan, n)]
    if (a.gomme !== b.gomme || a.age !== b.age || entrees.has(n) !== p.entrees.has(n)) return n
  }
  return p.fin + 1
}
