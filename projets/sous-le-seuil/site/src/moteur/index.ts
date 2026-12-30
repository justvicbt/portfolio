/** Tout le calcul de l'écran, sans affichage. Les effectifs viennent de `python -m seuil exporter`. */

/** Le cran de chaque scénario, de 0 (le plus permissif) à 11. 12 : désactivé. */
export type Reglage = readonly [number, number, number, number]
export const DESACTIVE = 12
export const SCENARIOS = [0, 1, 2, 3] as const

export interface Fichier {
  jours: number
  scenarios: { nom: string; crans: number[] }[]
  retenu: number[]
  schemas: string[]
  /** La page des données d'origine. */
  origine: string
  /** Quatre crans franchis, puis le nombre de comptes, et ainsi de suite. */
  comptes: number[]
  utiles: number[]
  reseaux: {
    crans: number[]
    /** x, y de chaque compte. */
    points: number[]
    /** Payeur, payé : rangs dans points. */
    liens: number[]
    paiements: number
    tentatives: number
    schemas: number[]
    montant: number
    suite: boolean
    gros_avant: boolean
  }[]
}

export interface Reseau {
  rang: number
  /** Nombre de crans franchis dans chaque scénario, de 0 à 12. */
  crans: Reglage
  points: number[]
  liens: number[]
  comptes: number
  paiements: number
  tentatives: number
  /** Le schéma le plus fréquent de ses tentatives. */
  schema: string
  montant: number
  /** Nombre de morceaux sans paiement entre eux. */
  morceaux: number
  /** Une de ses tentatives continue après la période étudiée. */
  suite: boolean
  /** Son plus gros paiement date d'avant les alertes, et aurait franchi un cran de Montant élevé plus haut. */
  grosAvant: boolean
}

export interface Donnees {
  jours: number
  crans: number[][]
  retenu: Reglage
  comptes: number[]
  utiles: number[]
  reseaux: Reseau[]
}

function compterMorceaux(comptes: number, liens: number[]): number {
  const parent = Array.from({ length: comptes }, (_, i) => i)
  const racine = (i: number): number => (parent[i] === i ? i : (parent[i] = racine(parent[i])))
  for (let i = 0; i < liens.length; i += 2) parent[racine(liens[i])] = racine(liens[i + 1])
  return parent.filter((p, i) => p === i).length
}

export const lire = (f: Fichier): Donnees => ({
  jours: f.jours,
  crans: f.scenarios.map((s) => s.crans),
  retenu: f.retenu as unknown as Reglage,
  comptes: f.comptes,
  utiles: f.utiles,
  reseaux: f.reseaux.map((r, rang) => ({
    rang,
    crans: r.crans as unknown as Reglage,
    points: r.points,
    liens: r.liens,
    comptes: r.points.length / 2,
    paiements: r.paiements,
    tentatives: r.tentatives,
    schema: f.schemas[r.schemas[0]],
    montant: r.montant,
    morceaux: compterMorceaux(r.points.length / 2, r.liens),
    suite: r.suite,
    grosAvant: r.gros_avant,
  })),
})

function compter(effectifs: number[], [m, d, c, p]: Reglage): number {
  let n = 0
  for (let i = 0; i < effectifs.length; i += 5) {
    if (effectifs[i] > m || effectifs[i + 1] > d || effectifs[i + 2] > c || effectifs[i + 3] > p) n += effectifs[i + 4]
  }
  return n
}

/** Comptes signalés au moins une fois sur toute la période. */
export const dossiers = (d: Donnees, r: Reglage): number => compter(d.comptes, r)
/** Dossiers où une transaction de blanchiment fait partie de celles qui ont déclenché l'alerte. */
export const utiles = (d: Donnees, r: Reglage): number => compter(d.utiles, r)
export const parJour = (d: Donnees, n: number): number => Math.round(n / d.jours)

export const estVu = ({ crans }: Pick<Reseau, 'crans'>, r: Reglage): boolean =>
  crans[0] > r[0] || crans[1] > r[1] || crans[2] > r[2] || crans[3] > r[3]
export const vus = (d: Donnees, r: Reglage): number => d.reseaux.reduce((n, x) => n + (estVu(x, r) ? 1 : 0), 0)

/** Le même réglage, avec un seul scénario changé. */
export const changer = (r: Reglage, scenario: number, cran: number): Reglage =>
  r.map((c, i) => (i === scenario ? Math.max(0, Math.min(DESACTIVE, cran)) : c)) as unknown as Reglage
export const memes = (a: Reglage, b: Reglage): boolean => a.every((c, i) => c === b[i])
export const seul = (scenario: number, cran: number): Reglage => changer([DESACTIVE, DESACTIVE, DESACTIVE, DESACTIVE], scenario, cran)

/** Dossiers en plus par jour, comme l'écran les affiche avant et après. */
const enPlus = (d: Donnees, avant: Reglage, apres: Reglage): number =>
  parJour(d, dossiers(d, apres)) - parJour(d, dossiers(d, avant))

/** Ce que change un cran de moins sur un scénario. null : il est déjà au plus bas. */
export function unCranPlusBas(d: Donnees, r: Reglage, scenario: number): { reseaux: number; dossiers: number } | null {
  if (r[scenario] === 0) return null
  const apres = changer(r, scenario, r[scenario] - 1)
  return { reseaux: vus(d, apres) - vus(d, r), dossiers: enPlus(d, r, apres) }
}

export interface Conseil {
  scenario: number
  cran: number
  /** Dossiers en plus sur toute la période : c'est lui qui départage. */
  cout: number
  dossiers: number
}

/** Le changement d'un seul scénario qui attrape ce réseau pour le moins de dossiers. null : aucun ne l'attrape, ou il est déjà vu. */
export function conseil(d: Donnees, r: Reglage, reseau: Pick<Reseau, 'crans'>): Conseil | null {
  if (estVu(reseau, r)) return null
  const avant = dossiers(d, r)
  let mieux: Conseil | null = null
  for (const scenario of SCENARIOS) {
    if (!reseau.crans[scenario]) continue
    // Un cran plus haut le manque, un cran plus bas coûte au moins autant.
    const cran = reseau.crans[scenario] - 1
    const apres = changer(r, scenario, cran)
    const cout = dossiers(d, apres) - avant
    if (!mieux || cout < mieux.cout) mieux = { scenario, cran, cout, dossiers: enPlus(d, r, apres) }
  }
  return mieux
}

/** Les réseaux qui passent, du moins cher à attraper au plus cher, puis ceux qu'aucun scénario ne peut voir.
 *  À prix égal, d'abord ceux dont on voit la fin, puis les plus petits. */
export function quiPassent(d: Donnees, r: Reglage): Reseau[] {
  return d.reseaux
    .filter((x) => !estVu(x, r))
    .map((x) => ({ x, cout: conseil(d, r, x)?.cout ?? Infinity }))
    .sort((a, b) => (a.cout === b.cout ? Number(a.x.suite) - Number(b.x.suite) || a.x.comptes - b.x.comptes || a.x.rang - b.x.rang : a.cout - b.cout))
    .map(({ x }) => x)
}

/** Par nombre de crans franchis dans un scénario, de 0 à 12 : les dossiers qu'il ouvre à lui seul en descendant jusqu'à ce cran. */
export function parCran(d: Donnees, scenario: number): { dossiers: number[]; utiles: number[] } {
  const ranger = (effectifs: number[]) => {
    const lignes = Array<number>(DESACTIVE + 1).fill(0)
    for (let i = 0; i < effectifs.length; i += 5) lignes[effectifs[i + scenario]] += effectifs[i + 4]
    return lignes
  }
  return { dossiers: ranger(d.comptes), utiles: ranger(d.utiles) }
}
