import { type Course, NEUTRE, arrets, purgesReelles, resteReel } from './course.ts'
import { mediane, rangDe } from './nombres.ts'
import type { Gomme, Plan } from './types.ts'

export const EPS = 1e-6
const TRAFIC_S = 1.5
const VOISINS = 4
/** Au-delà de la perte médiane, hors pénalité, un arrêt sous drapeau vert est raté. */
const RATE_S = 5

/** Rivaux dans une fenêtre neutralisée à la fin d'un tour, rangés dans l'ordre attendu de la file. */
export interface TourDeFile {
  heures: number[]
  retards: number[]
  passages: number[]
}

export interface Fenetre {
  debut: number
  fin: number
  /** Un élément par tour, null si plus aucun rival n'est en piste. */
  file: (TourDeFile | null)[]
}

/** Ce qui ne dépend pas du plan choisi : tours de référence, surcoût des vrais arrêts, file des rivaux. */
export interface Pilote {
  course: Course
  j: number
  plan: Plan
  entrees: Set<number>
  /** Dernier tour du pilote. */
  fin: number
  T: Float64Array
  duree: Float64Array
  etat: string[]
  rivaux: number[]
  /** [tour][rival] */
  TT: Float64Array[]
  passages: Float64Array
  /** Rivaux qui rendent un duel sans objet à ce tour : aux stands ou au ralenti. */
  hors: boolean[][]
  attendu: Float64Array[]
  tete: Float64Array
  tourVert: number
  base: Float64Array
  niveau: number
  surcout: Map<number, number>
  /** Vrais arrêts ratés : tour d'entrée -> secondes perdues au-delà de la perte médiane. */
  rates: Map<number, number>
  fenetres: Fenetre[]
  penalites: [heure: number, secondes: number][]
  purgesReelles: (number | null)[]
  /** Secondes purgées à chaque vrai arrêt. */
  purges: Map<number, number>
  reste: number
  restes: number[]
}

export function numeroTrain(plan: Plan, n: number): number {
  let i = 0
  while (i + 1 < plan.length && plan[i + 1][0] <= n) i++
  return i
}

export function pneuAuTour(plan: Plan, n: number): { gomme: Gomme; age: number } {
  const [debut, gomme, age] = plan[numeroTrain(plan, n)]
  return { gomme: gomme as Gomme, age: age + n - debut }
}

/** Le pilote suit-il de près une voiture sur la ligne, retardataires compris ? */
export function dansLeTrafic(passages: Float64Array, t: number): boolean {
  const i = rangDe(passages, t - EPS) - 1
  return i >= 0 && t - passages[i] < TRAFIC_S - EPS
}

/** Effet des pneus et de la tendance sur un tour, pour un jeu de paramètres m. */
function effet(gommes: Gomme[], m: ArrayLike<number>, plan: Plan, n: number): number {
  const { gomme, age } = pneuAuTour(plan, n)
  const i = gommes.indexOf(gomme)
  return m[i] + m[gommes.length + i] * age + m[2 * gommes.length] * n
}

export function preparerPilote(c: Course, code: string): Pilote {
  const j = c.pilotes.findIndex((p) => p.code === code)
  const fiche = c.pilotes[j]
  if (!fiche?.modifiable) throw new Error(`${code} n'est pas modifiable : ${fiche?.raison ?? "il n'a pas couru"}`)
  const { modele, airSale } = c.par
  const { plan } = fiche
  const rivaux = c.pilotes.map((_, i) => i).filter((i) => i !== j)
  const colonne = (table: Float64Array[]) => Float64Array.from(table, (l) => l[j])
  const T = colonne(c.T)
  const duree = colonne(c.duree)
  const etat = c.etat.map((l) => l[j])
  const fin = T.findLastIndex(Number.isFinite)
  const TT = c.T.map((l) => Float64Array.from(rivaux, (i) => l[i]))
  const passages = Float64Array.from(TT.flatMap((l) => Array.from(l)).filter(Number.isFinite)).sort()
  const entrees = new Set(arrets(plan))

  const vrai = new Float64Array(fin + 1).fill(NaN)
  const nu = new Float64Array(fin + 1).fill(NaN)
  for (let n = 2; n <= fin; n++) {
    if (!c.normal[n][j]) continue
    vrai[n] = duree[n] - airSale * Number(dansLeTrafic(passages, T[n - 1]))
    nu[n] = vrai[n] - effet(modele.gommes, modele.moyenne, plan, n)
  }
  // Tours d'entrée, de sortie ou neutralisés : le rythme vient des tours voisins.
  const base = vrai.slice()
  for (let n = 2; n <= fin; n++) {
    if (!Number.isNaN(vrai[n])) continue
    const voisins = nu.slice(Math.max(n - VOISINS, 0), n + VOISINS + 1)
    base[n] = mediane(voisins.some(Number.isFinite) ? voisins : nu) + effet(modele.gommes, modele.moyenne, plan, n)
  }
  const surcout = new Map<number, number>()
  for (const e of entrees) {
    for (const n of [e, e + 1]) {
      if (n >= 2 && n <= fin && Number.isFinite(duree[n]) && 'GY'.includes(etat[n])) surcout.set(n, duree[n] - base[n])
    }
  }

  const { penalites } = fiche
  const reelles = purgesReelles(c, j)
  const purges = new Map<number, number>()
  reelles.forEach((e, i) => {
    if (e !== null) purges.set(e, (purges.get(e) ?? 0) + penalites[i][1])
  })
  const rates = new Map<number, number>()
  for (const e of entrees) {
    const [entree, sortie] = [surcout.get(e), surcout.get(e + 1)]
    if (entree === undefined || sortie === undefined) continue
    const enPlus = entree + sortie - (purges.get(e) ?? 0) - c.par.perteMediane
    if (enPlus > RATE_S) rates.set(e, enPlus)
  }
  const p: Pilote = {
    course: c, j, plan, entrees, fin, T, duree, etat, rivaux, TT, passages,
    hors: c.stands.map((l, n) => rivaux.map((i) => l[i] || c.lent[n][i])),
    attendu: c.attendu.map((l) => Float64Array.from(rivaux, (i) => l[i])),
    tete: Float64Array.from(TT, (l) => l.reduce((min, t) => (t < min || Number.isNaN(min) ? t : min), NaN)),
    tourVert: mediane(c.duree.flatMap((l, n) => rivaux.filter((i) => c.propre[n][i]).map((i) => l[i]))),
    base, niveau: fiche.niveau ?? mediane(nu), surcout, rates, fenetres: [],
    penalites, purgesReelles: reelles, purges, reste: resteReel(c, j), restes: rivaux.map((i) => resteReel(c, i)),
  }
  for (let n = 2; n <= fin; n++) {
    if (!NEUTRE.includes(etat[n])) continue
    const debut = n
    while (n < fin && NEUTRE.includes(etat[n + 1])) n++
    p.fenetres.push({ debut, fin: n, file: fileDesRivaux(p, debut, n) })
  }
  return p
}

/** Part d'une perte normale payée au tour n par un arrêt entré au tour e : rien sous drapeau rouge. */
function partNeutralisee(p: Pilote, n: number, e: number): number {
  const { ratioSc, partEntree } = p.course.par
  if (p.etat[n] !== 'S') return 0
  return ratioSc * (n === e ? partEntree : n === e + 1 ? 1 - partEntree : 0)
}

/** Part d'une perte normale payée entre les tours a et x. */
export function coutNeutralise(p: Pilote, a: number, x: number, e: number): number {
  let s = 0
  for (let n = Math.max(a, e); n <= Math.min(x, e + 1); n++) s += partNeutralisee(p, n, e)
  return s
}

/** Tours de retard à l'heure t, comptés à l'entrée de la fenêtre : passages de la tête depuis le tour a. */
export function retard(p: Pilote, a: number, t: number): number {
  let s = 0
  for (let n = a; n < p.tete.length; n++) s += Number(p.tete[n] <= t)
  return s
}

function fileDesRivaux(p: Pilote, a: number, fin: number): (TourDeFile | null)[] {
  const { course: c, TT } = p
  const entrees = p.rivaux.map((i) => arrets(c.pilotes[i].plan))
  const out: (TourDeFile | null)[] = []
  for (let x = a; x <= fin; x++) {
    // Une voiture qui n'ira pas au bout du tour suivant abandonne : elle ne sert pas de repère.
    const ici = p.rivaux.map((_, i) => i).filter((i) =>
      Number.isFinite(TT[x][i]) && Number.isFinite(TT[a - 1][i]) && (x === c.tours || Number.isFinite(TT[x + 1][i])))
    const heure = (i: number) => TT[a - 1][i] + c.par.perteMediane * entrees[i].reduce((s, e) => s + coutNeutralise(p, a, x, e), 0)
    const ordre = ici.map((i) => ({ heure: heure(i), retard: retard(p, a, TT[a - 1][i]), passage: TT[x][i] }))
      .sort((u, v) => u.heure - v.heure)
    out.push(ordre.length === 0 ? null : {
      heures: ordre.map((o) => o.heure),
      retards: ordre.map((o) => o.retard),
      passages: ordre.map((o) => o.passage).sort((u, v) => u - v),
    })
  }
  return out
}
