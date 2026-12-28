import { arrets } from './course.ts'
import { Duels } from './duels.ts'
import { traverser } from './file.ts'
import { arrondir } from './nombres.ts'
import { type Pilote, dansLeTrafic, numeroTrain, pneuAuTour } from './pilote.ts'
import { Purges } from './purges.ts'
import { type Rates, suivreRates } from './rates.ts'
import type { Tirage } from './tirages.ts'
import type { Plan } from './types.ts'

export interface Arrivee {
  /** Heure à la fin de chaque tour ; la ligne 0 est vide. */
  T: Float64Array
  /** Pénalités jamais purgées, à ajouter au temps final. */
  reste: number
  /** Tour où chaque pénalité est purgée ; null : elle s'ajoute au temps final. */
  purges: (number | null)[]
}

/** D'où vient l'écart avec la vraie course, en secondes gagnées ; la somme est le gain à l'arrivée. */
export interface Causes {
  pneus: number
  arrets: number
  /** Secondes perdues à un arrêt raté, rendues ou déplacées. */
  rates: number
  trafic: number
  /** Écarts effacés derrière la safety car ou sous drapeau rouge, arrêts pendant la fenêtre compris. */
  neutralisations: number
  penalites: number
}

export const sansCause = (): Causes => ({ pneus: 0, arrets: 0, rates: 0, trafic: 0, neutralisations: 0, penalites: 0 })

interface Options {
  /** Tout recalculer, même si le plan est le vrai. */
  forcer?: boolean
  /** Par défaut, le surcoût d'un arrêt raté suit cet arrêt. */
  rates?: Rates
  /** Reçoit les causes, si elles sont demandées. */
  causes?: Causes
}

/**
 * La course réelle d'un pilote, où seuls changent les effets de sa stratégie :
 * tour rejoué = tour de référence + (pneus choisis − vrais pneus) + air sale + arrêt + duels.
 */
export function rejouer(p: Pilote, plan: Plan, tirage: Tirage, { forcer = false, rates = suivreRates(p, plan), causes }: Options = {}): Arrivee {
  const { modele, airSale, partEntree, perteMediane, ratioVsc } = p.course.par
  const { gommes, moyenne } = modele
  const k = gommes.length
  const liste = arrets(plan)
  const entrees = new Set(liste)
  const gardes = new Set(liste.filter((e) => p.entrees.has(e) && !rates.refaits.has(e)))
  const T = p.T.slice(0, p.fin + 1)
  const premier = forcer ? 2 : premierEcart(p, plan, entrees, rates)
  const purges = new Purges(p, premier)
  if (premier > p.fin) return { T, reste: purges.reste(), purges: purges.tours }

  const stops = liste.map((e, i) => ({ e, perte: tirage.pertes[i + 1] }))
  const perteDe = new Map(stops.map(({ e, perte }) => [e, perte]))
  const duels = new Duels(p, tirage, premier)
  let t = T[premier - 1]
  for (let n = premier; n <= p.fin; n++) {
    const avant = t
    const fenetre = p.fenetres.find((f) => f.debut <= n && n <= f.fin)
    if (fenetre) {
      const heures = traverser(p, tirage, fenetre, fenetre.debut === n ? t : p.T[fenetre.debut - 1], stops, purges, rates.ajouts)
      const debut = n
      for (; n <= fenetre.fin; n++) T[n] = heures[n - fenetre.debut]
      n = fenetre.fin
      t = T[n]
      duels.oublier()
      if (causes) causes.neutralisations += p.T[n] - p.T[debut - 1] - (t - avant)
      continue
    }
    const vsc = p.etat[n] === 'V'
    const arret = entrees.has(n) || entrees.has(n - 1)
    const choisi = pneuAuTour(plan, n)
    const vrai = pneuAuTour(p.plan, n)
    const [i, i0] = [gommes.indexOf(choisi.gomme), gommes.indexOf(vrai.gomme)]
    const train = numeroTrain(plan, n)
    const alea = train !== numeroTrain(p.plan, n) || i !== i0 ? tirage.aleas[train] : 0
    const effet = tirage.m[i] - tirage.m[i0] + tirage.m[k + i] * choisi.age - tirage.m[k + i0] * vrai.age
    let x: number
    if (vsc) {
      x = p.duree[n]       // chaque voiture subit une durée de VSC différente : on part de son propre tour
    } else {
      x = p.base[n] + effet + alea
      if (!arret && dansLeTrafic(p.passages, t)) x += airSale
    }
    for (const [e, part] of [[n, partEntree], [n - 1, 1 - partEntree]]) {
      if (vsc && p.entrees.has(e)) {
        if (!entrees.has(e)) x -= perteMediane * part * ratioVsc
      } else if (entrees.has(e)) {
        x += gardes.has(e) ? (p.surcout.get(n) ?? NaN) : (perteDe.get(e) ?? NaN) * part * (vsc ? ratioVsc : 1)
      }
      x += part * (rates.ajouts.get(e) ?? 0)
    }
    let penalite = 0
    if (p.penalites.length) {
      if (entrees.has(n)) purges.purger(n, t + x)
      penalite = purges.surcout(n, gardes)
      x += penalite
    }
    const libre = t + x
    t = arrondir(vsc || arret ? libre : duels.jouer(n, t, libre, p.niveau + moyenne[i] + moyenne[k + i] * choisi.age + alea))
    T[n] = t
    if (causes) {
      const pneus = vsc ? 0 : effet + alea
      let [stands, rate] = [0, 0]
      for (const [e, part] of [[n, partEntree], [n - 1, 1 - partEntree]]) {
        rate += part * (rates.ajouts.get(e) ?? 0)
        if (gardes.has(e)) continue
        if (entrees.has(e) && !(vsc && p.entrees.has(e))) stands += (perteDe.get(e) ?? NaN) * part * (vsc ? ratioVsc : 1)
        if (!p.entrees.has(e)) continue
        if (vsc) {
          if (!entrees.has(e)) stands -= perteMediane * part * ratioVsc
          continue
        }
        // Le vrai arrêt a quitté ce tour : avec lui partent sa perte, son surcoût s'il était raté et la pénalité qu'il purgeait.
        const [enTrop, purge] = [part * (p.rates.get(e) ?? 0), part * (p.purges.get(e) ?? 0)]
        rate -= enTrop
        penalite -= purge
        stands -= (p.surcout.get(n) ?? NaN) - enTrop - purge
      }
      causes.pneus -= pneus
      causes.arrets -= stands
      causes.rates -= rate
      causes.penalites -= penalite
      causes.trafic += p.duree[n] - (t - avant) + pneus + stands + rate + penalite
    }
  }
  const reste = purges.reste()
  if (causes) causes.penalites += p.reste - reste
  return { T, reste, purges: purges.tours }
}

/** Premier tour où le plan choisi s'écarte du vrai ; après l'arrivée s'il n'y en a pas. */
function premierEcart(p: Pilote, plan: Plan, entrees: Set<number>, rates: Rates): number {
  for (let n = 2; n <= p.fin; n++) {
    const [a, b] = [pneuAuTour(plan, n), pneuAuTour(p.plan, n)]
    if (a.gomme !== b.gomme || a.age !== b.age || entrees.has(n) !== p.entrees.has(n) || rates.refaits.has(n)) return n
  }
  return p.fin + 1
}
