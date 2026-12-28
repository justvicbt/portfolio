import { mediane } from './nombres.ts'
import type { FichierCourse, FichierModele, FichierPilote, Gomme, Plan } from './types.ts'

const VOISINS = 4
const RATIO_LENT = 1.07
const MARGE_AGE = 3
const TRAINS_MAX = 8
/** Nom des gommes dans une phrase : « en médium ». */
export const EN_GOMME: Record<Gomme, string> = { S: 'tendre', M: 'médium', H: 'dur', I: 'intermédiaire', W: 'pluie' }

/** G vert, Y jaune, V VSC, S safety car, R drapeau rouge, . tour absent. */
export const NEUTRE = 'SR'

/** Paramètres de la course, prêts pour le calcul. */
export interface Parametres {
  modele: FichierModele
  pertes: number[]
  perteMediane: number
  partEntree: number
  airSale: number
  ratioSc: number
  ratioVsc: number
  duel: number[]
  duelCovariance: number[][]
}

/** Tableaux [tour][pilote], ligne 0 vide : la ligne n est la fin du tour n. Pilotes par ordre alphabétique. */
export interface Course {
  tours: number
  trainsMin: number
  pilotes: FichierPilote[]
  T: Float64Array[]
  duree: Float64Array[]
  etat: string[][]
  stands: boolean[][]
  propre: boolean[][]
  normal: boolean[][]
  lent: boolean[][]
  /** Rythme de chaque pilote d'après le modèle, tendance exclue. */
  attendu: Float64Array[]
  liberations: number[]
  par: Parametres
}

/** Tour d'entrée aux stands : le dernier tour de chaque train. */
export function arrets(plan: Plan): number[] {
  return plan.slice(1).map((t) => t[0] - 1)
}

export function lireCourse(f: FichierCourse): Course {
  if (!f.modele || !f.stands || !f.saison) throw new Error(`course non rejouable : ${f.confiance.raison}`)
  const pilotes = [...f.pilotes].sort((a, b) => (a.code < b.code ? -1 : 1))
  const tours = f.course.tours
  const table = <V>(valeur: (p: FichierPilote, n: number) => V) =>
    Array.from({ length: tours + 1 }, (_, n) => pilotes.map((p) => valeur(p, n)))
  const T = table((p, n) => p.passages[n - 1] ?? NaN).map((l) => Float64Array.from(l))
  const duree = T.map((ligne, n) => ligne.map((t, j) => (n < 2 ? NaN : t - T[n - 1][j])))
  const etat = table((p, n) => p.etat_piste[n - 1] ?? '.')
  const stands = table((p, n) => p.stands[n - 1] === '1')
  const propre = table((p, n) => p.propres[n - 1] === '1')
  const normal = table(() => false)
  for (let n = 2; n <= tours; n++) {
    pilotes.forEach((_, j) => {
      normal[n][j] = !stands[n][j] && 'GY'.includes(etat[n][j]) && Number.isFinite(duree[n][j])
    })
  }
  const propres = pilotes.map((_, j) => duree.map((l, n) => (propre[n][j] ? l[j] : NaN)))
  const toutes = mediane(propres.flat())
  const seuils = propres.map((v) => {
    const m = mediane(v)
    return RATIO_LENT * (Number.isNaN(m) ? toutes : m)
  })
  const { covariance, moyenne } = f.saison.depassement
  return {
    tours, trainsMin: f.course.trains_min, pilotes, T, duree, etat, stands, propre, normal,
    lent: duree.map((l) => Array.from(l, (x, j) => x > seuils[j])),
    attendu: rythmeAttendu(f.modele, pilotes, tours, T, duree, normal),
    liberations: f.liberations,
    par: {
      modele: f.modele, pertes: f.stands.pertes, perteMediane: mediane(f.stands.pertes), partEntree: f.stands.part_entree,
      airSale: f.saison.air_sale, ratioSc: f.saison.ratio_sc, ratioVsc: f.saison.ratio_vsc, duel: moyenne, duelCovariance: covariance,
    },
  }
}

/** Sans gomme estimée ou sans niveau, la médiane de ses tours voisins remplace le modèle. */
function rythmeAttendu(mod: FichierModele, pilotes: FichierPilote[], tours: number, T: Float64Array[], duree: Float64Array[],
  normal: boolean[][]): Float64Array[] {
  const k = mod.gommes.length
  const tendance = mod.moyenne[2 * k]
  const out = T.map((l) => l.map(() => NaN))
  pilotes.forEach((p, j) => {
    p.pneus.forEach(([debut, gomme, age], r) => {
      const i = mod.gommes.indexOf(gomme as Gomme)
      if (i < 0 || age === null || p.niveau === null) return
      const suivant = p.pneus[r + 1]?.[0] ?? p.passages.length + 1
      for (let n = debut; n < suivant; n++) out[n][j] = mod.moyenne[i] + mod.moyenne[k + i] * (age + n - debut) + p.niveau
    })
    const nu = T.map((_, n) => (normal[n][j] ? duree[n][j] - tendance * n : NaN))
    for (let n = 1; n <= tours; n++) {
      if (Number.isNaN(out[n][j]) && Number.isFinite(T[n][j])) out[n][j] = mediane(nu.slice(Math.max(n - VOISINS, 0), n + VOISINS + 1))
    }
  })
  return out
}

/** Tour d'entrée où chaque pénalité est purgée dans la vraie course ; null : elle s'ajoute au temps final. */
export function purgesReelles(c: Course, j: number): (number | null)[] {
  const libres = arrets(c.pilotes[j].plan).filter((e) => c.etat[e][j] !== 'R')
  return c.pilotes[j].penalites.map(([heure]) => libres.find((e) => c.T[e][j] > heure) ?? null)
}

/** Pénalités jamais purgées, en secondes. */
export function resteReel(c: Course, j: number): number {
  const purges = purgesReelles(c, j)
  return c.pilotes[j].penalites.reduce((s, [, secondes], i) => s + (purges[i] === null ? secondes : 0), 0)
}

/** Pourquoi un plan choisi n'est pas rejouable, ou null. */
export function refus(c: Course, plan: Plan): string | null {
  const debuts = plan.map((t) => t[0])
  const croissants = debuts.every((d, i) => i === 0 || d > debuts[i - 1])
  if (!croissants || debuts[0] !== 1 || debuts[debuts.length - 1] > c.tours || plan.length > TRAINS_MAX) {
    return "les tours d'arrêt ne se suivent pas"
  }
  for (const [i, [debut, gomme, age]] of plan.entries()) {
    const vu = gomme && c.par.modele.gommes.includes(gomme) ? c.par.modele.age_max[gomme] : undefined
    if (vu === undefined) return `l'usure du pneu ${gomme ? EN_GOMME[gomme] : 'inconnu'} n'est pas estimée sur cette course`
    if (age + (debuts[i + 1] ?? c.tours + 1) - 1 - debut > vu + MARGE_AGE) {
      return `relais trop long, personne n'a dépassé ${vu} tours en ${EN_GOMME[gomme!]} ce jour-là`
    }
  }
  if (new Set(plan.map((t) => t[1])).size < 2) return 'le règlement impose deux gommes différentes'
  if (plan.length < c.trainsMin) return `cette course imposait ${c.trainsMin} trains de pneus`
  return null
}
