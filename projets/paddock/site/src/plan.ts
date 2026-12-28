import { type Course, type Gomme, type Pilote, type Plan, type Train, refus } from './moteur/index.ts'

export const TRAINS_MAX = 8

/** Un plan lu dans l'adresse peut contenir n'importe quoi : il faut au moins pouvoir le dessiner. */
export const dessinable = (plan: Plan, fin: number) =>
  plan[0][0] === 1 && plan.every(([debut], i) => debut <= fin && (i === 0 || debut > plan[i - 1][0]))

/** Premier et dernier tour d'arrêt possibles pour le train i, entre ses voisins. */
export const bornes = (plan: Plan, i: number, fin: number): [min: number, max: number] =>
  [plan[i - 1][0], (plan[i + 1]?.[0] ?? fin + 1) - 2]

export function deplacer(plan: Plan, i: number, tour: number, fin: number): Plan {
  const [min, max] = bornes(plan, i, fin)
  const debut = Math.min(Math.max(tour, min), max) + 1
  return plan.map((t, k): Train => (k === i ? [debut, t[1], t[2]] : t))
}

/** Un train garde l'âge du vrai train de même rang et de même gomme ; sinon il est neuf. */
export const changerGomme = (plan: Plan, i: number, gomme: Gomme, reel: Plan): Plan =>
  plan.map((t, k): Train => (k === i ? [t[0], gomme, reel[i]?.[1] === gomme ? reel[i][2] : 0] : t))

export const retirer = (plan: Plan, i: number): Plan => plan.filter((_, k) => k !== i)

/** Coupe le relais le plus long en deux, avec un train neuf ; la même gomme si le plan reste permis. */
export function ajouter(c: Course, p: Pilote, plan: Plan): Plan {
  const longueurs = plan.map(([debut], i) => (plan[i + 1]?.[0] ?? p.fin + 1) - debut)
  const i = longueurs.indexOf(Math.max(...longueurs))
  const essais = [plan[i][1]!, ...c.par.modele.gommes].map((gomme): Plan =>
    [...plan.slice(0, i + 1), [plan[i][0] + (longueurs[i] >> 1), gomme, 0], ...plan.slice(i + 1)])
  return essais.find((e) => !refus(c, e)) ?? essais[0]
}

/**
 * Où poser des libellés sur une ligne sans qu'ils se touchent : chacun au plus près de sa place, dans l'ordre, et tous entre les bords.
 * places et largeurs en pixels ; rend le bord gauche de chacun.
 */
export function espacer(places: number[], largeurs: number[], total: number, jeu = 6): number[] {
  const x = [...places]
  for (let i = 1; i < x.length; i++) x[i] = Math.max(x[i], x[i - 1] + largeurs[i - 1] + jeu)
  for (let i = x.length - 1; i >= 0; i--) x[i] = Math.min(x[i], (i === x.length - 1 ? total : x[i + 1] - jeu) - largeurs[i])
  return x
}
