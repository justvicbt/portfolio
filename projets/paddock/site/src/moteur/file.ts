import { borner, arrondir, rangDe } from './nombres.ts'
import { type Fenetre, type Pilote, type TourDeFile, coutNeutralise, retard } from './pilote.ts'
import type { Purges } from './purges.ts'
import { FENETRES_MAX, type Tirage } from './tirages.ts'

const ECART_FILE_S = 1.0
/** Tour d'un retardataire autorisé à reprendre son tour, en tours verts. */
const ALLURE_LIBEREE = 1.03

/**
 * Heures dans une fenêtre neutralisée, du premier au dernier tour, pour une entrée à l'heure donnée. Le vrai plan suit le
 * même calcul : seul l'écart entre les deux s'ajoute à la vraie course.
 */
export function traverser(p: Pilote, tirage: Tirage, f: Fenetre, entree: number, arretsChoisis: { e: number; perte: number }[],
  purges: Purges, ajouts: Map<number, number>): number[] {
  const { debut: a, fin } = f
  const { perteMediane } = p.course.par
  const erreur = tirage.file[Math.min(p.fenetres.indexOf(f), FENETRES_MAX - 1)]
  const dedans = (e: number) => e >= a - 1 && e <= fin
  const choisis = arretsChoisis.filter(({ e }) => dedans(e))
    .map(({ e, perte }) => ({ e, perte: p.entrees.has(e) ? perteMediane : perte }))
  const vrais = [...p.entrees].filter(dedans).map((e) => ({ e, perte: perteMediane, purge: p.purges.get(e) ?? 0 }))
  const reel = attendre(p, f, erreur, p.T[a - 1], vrais)
  const heures = (secondes: (e: number) => number) =>
    attendre(p, f, erreur, entree, choisis.map((s) => ({ ...s, purge: secondes(s.e) + (ajouts.get(s.e) ?? 0) }))).map((t, i) => arrondir(p.T[a + i] + (t - reel[i])))

  // Un premier calcul avec les vraies purges des arrêts gardés dit à quelle heure finit chaque arrêt, donc ce qu'il purge.
  const avant = new Map(choisis.map(({ e }) => [e, purges.faites.get(e) ?? p.purges.get(e) ?? 0]))
  const T = heures((e) => avant.get(e) ?? 0)
  for (const { e } of choisis) if (!purges.faites.has(e)) purges.purger(e, T[e - a])
  const inchange = choisis.every(({ e }) => purges.faites.get(e) === avant.get(e))
  return inchange ? T : heures((e) => purges.faites.get(e) ?? 0)
}

/** Heure attendue à chaque tour de la fenêtre, d'après les seuls rivaux. */
function attendre(p: Pilote, f: Fenetre, erreur: number, entree: number, stops: { e: number; perte: number; purge: number }[]): number[] {
  const { debut: a, fin } = f
  const { tours, liberations, par } = p.course
  const monRetard = retard(p, a, entree)
  const out: number[] = []
  let avant = entree
  for (let x = a; x <= fin; x++) {
    const file = f.file[x - a]
    if (!file) {
      avant += p.tourVert
      out.push(avant)
      continue
    }
    let moi = entree + erreur
    for (const { e, perte } of stops) if (e <= x) moi += perte * coutNeutralise(p, a, x, e)
    // Une pénalité coûte toute sa durée, même derrière la safety car.
    for (const { e, purge } of stops) if (e <= x) moi += purge * (e < a ? 1 - par.partEntree : e === x ? par.partEntree : 1)
    avant = placer(p, file, x, moi, avant, monRetard, liberations.some((l) => entree < l && l <= avant), tours)
    out.push(avant)
  }
  return out
}

/** Heure de passage à la fin du tour x : une voiture ne se cale que sur une voiture de son tour. */
function placer(p: Pilote, { heures: v, retards, passages }: TourDeFile, x: number, moi: number, avant: number, monRetard: number,
  liberee: boolean, tours: number): number {
  const rang = rangDe(v, moi)
  const m = v.length
  if (rang === 0) return passages[0] - ECART_FILE_S
  const a = rang - 1
  const b = Math.min(rang, m - 1)
  if (rang < m && retards[a] === retards[b]) {
    const part = borner((moi - v[a]) / Math.max(v[b] - v[a], 1e-6), 0.02, 0.98)
    return passages[a] + part * (passages[b] - passages[a])
  }
  const resserre = resserrement(v, passages, retards, monRetard)
  if (retards[a] === monRetard) {
    const derriere = passages[a] + Math.max(Math.min(ECART_FILE_S, moi - v[a]), resserre * (moi - v[a]))
    return rang < m ? Math.min(derriere, passages[b] - 0.1) : derriere
  }
  if (rang < m && retards[b] === monRetard) {
    const devant = passages[b] - Math.max(Math.min(ECART_FILE_S, v[b] - moi), resserre * (v[b] - moi))
    return Math.max(devant, passages[a] + 0.1)
  }
  // Seule dans son tour : elle suit la tête avec son retard, puis roule à son allure une fois autorisée à le reprendre.
  if (liberee || monRetard <= retards[a]) return Math.max(avant + ALLURE_LIBEREE * p.tourVert, passages[a] + ECART_FILE_S)
  const y = Math.min(x + Math.max(monRetard - retards[a], 0), tours)
  const duree = p.tete[y] - p.tete[y - 1]
  return avant + (Number.isFinite(duree) ? duree : p.tourVert)
}

/** Part des écarts d'entrée qui reste dans la file à ce tour, mesurée sur les voitures du même tour. */
function resserrement(v: number[], passages: number[], retards: number[], monRetard: number): number {
  const part = (i: number, k: number) => (v[k] > v[i] ? borner((passages[k] - passages[i]) / (v[k] - v[i]), 0, 1) : null)
  const i = retards.indexOf(monRetard)
  const duTour = i < 0 ? null : part(i, retards.lastIndexOf(monRetard))
  return duTour ?? part(0, v.length - 1) ?? 0
}
