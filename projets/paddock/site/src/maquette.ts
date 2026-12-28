/**
 * La maquette du circuit : le tracé réel, vu en perspective. Le relief n'est pas mesuré : tout est à plat, sauf le passage du
 * dessus quand le circuit se croise. Aucune dépendance, aucun accès à la page : tout se teste avec vitest.
 */

/** Points du fichier de course : x, y, vitesse en km/h ou null. */
export type Points = readonly (readonly [number, number, number | null])[]

/** Rotation et hauteur de l'œil, en radians. haut : 0 au ras du sol, π/2 du dessus. */
export interface Vue { cap: number; haut: number }

/** Rectangle à remplir, en unités du dessin. */
export interface Cadre { x0: number; y0: number; x1: number; y1: number }

/** x et y dans le dessin ; echelle : taille d'une unité du circuit à cet endroit ; loin : distance à l'œil. */
export interface Point { x: number; y: number; echelle: number; loin: number }

const RECUL = 3.1                 // distance de l'œil au centre ; le circuit va de -1 à 1 sur son plus grand côté
const DEMI_LARGEUR = 0.024
const EPAISSEUR = 0.045
const PONT = { hauteur: 0.085, plat: 0.05, pente: 0.3, croisement: 0.24 }   // croisement : ce que le pont peut cacher, vu au plus bas
const OMBRE = { dx: 0.05, dy: -0.05 }
const BLOC = 6                    // segments par bloc : les blocs se dessinent du plus loin au plus proche
const BAS_KMH = 30
const BOUCLE_MIN = 0.05          // en part de tour

export interface Socle {
  X: number[]
  Y: number[]
  Z: number[]
  /** Normale au tracé, vers la gauche. */
  nx: number[]
  ny: number[]
  /** Temps cumulé à chaque point, de 0 à 1. */
  temps: number[]
  /** Points où le tracé passe au-dessus de lui-même. */
  ponts: number[]
  /** Blocs qui forment ces ponts : on les redessine par-dessus ce qui passe dessous. */
  blocsPont: Set<number>
}

const modulo = (a: number, n: number) => ((a % n) + n) % n

export function socle(points: Points): Socle {
  const N = points.length
  const [xs, ys] = [points.map((p) => p[0]), points.map((p) => p[1])]
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)]
  const demi = Math.max(x1 - x0, y1 - y0) / 2
  const X = xs.map((x) => (x - (x0 + x1) / 2) / demi)
  const Y = ys.map((y) => (y - (y0 + y1) / 2) / demi)
  const connues = points.flatMap((p) => p[2] ?? [])
  const moyenne = connues.reduce((s, v) => s + v, 0) / connues.length
  const cumul = [0]
  const longueur = [0]
  for (let i = 0; i < N; i++) {
    const j = (i + 1) % N
    const d = Math.hypot(X[j] - X[i], Y[j] - Y[i])
    longueur.push(longueur[i] + d)
    cumul.push(cumul[i] + d / Math.max(((points[i][2] ?? moyenne) + (points[j][2] ?? moyenne)) / 2, BAS_KMH))
  }
  const ponts = croisements(X, Y, longueur)
  const Z = X.map((_, i) => Math.max(0, ...ponts.map((p) => {
    const ecart = Math.abs(longueur[i] - longueur[p])
    const loin = Math.min(ecart, longueur[N] - ecart)
    const r = Math.max(0, 1 - Math.max(0, loin - PONT.plat) / PONT.pente)
    return PONT.hauteur * r * r * (3 - 2 * r)
  })))
  const blocsPont = new Set(Array.from({ length: Math.ceil(N / BLOC) }, (_, b) => b).filter((b) => ponts.some((p) => {
    const ecart = Math.abs(longueur[Math.min(b * BLOC + BLOC / 2, N - 1)] - longueur[p])
    return Math.min(ecart, longueur[N] - ecart) < PONT.croisement
  })))
  const normales = X.map((_, i) => {
    const [a, b] = [modulo(i - 1, N), (i + 1) % N]
    const [dx, dy] = [X[b] - X[a], Y[b] - Y[a]]
    const l = Math.hypot(dx, dy) || 1
    return [-dy / l, dx / l]
  })
  return { X, Y, Z, nx: normales.map((n) => n[0]), ny: normales.map((n) => n[1]), temps: cumul.map((t) => t / cumul[N]), ponts, blocsPont }
}

/**
 * Le second passage de chaque croisement : c'est lui qu'on fait passer au-dessus, comme à Suzuka. Une boucle minuscule n'en est pas
 * un : à la fermeture du tour, le dernier point du tracé dépasse parfois le premier (Melbourne et Monza 2025).
 */
function croisements(X: number[], Y: number[], longueur: number[]): number[] {
  const N = X.length
  const cote = (o: number, a: number, b: number) => (X[a] - X[o]) * (Y[b] - Y[o]) - (Y[a] - Y[o]) * (X[b] - X[o])
  const out: number[] = []
  for (let i = 0; i < N; i++) {
    for (let j = i + 2; j < N; j++) {
      const [a, b, c, d] = [i, (i + 1) % N, j, (j + 1) % N]
      const boucle = (longueur[j] - longueur[i]) / longueur[N]
      if (Math.min(boucle, 1 - boucle) < BOUCLE_MIN) continue
      if (cote(a, b, c) * cote(a, b, d) < 0 && cote(c, d, a) * cote(c, d, b) < 0) out.push(j)
    }
  }
  return out
}

/** Sous le pont ou loin de lui ; dessus ; devant, du côté de l'œil : son mât se dessine alors par-dessus le pont. */
export type Etage = 'dessous' | 'pont' | 'devant'

export interface Projection {
  /** Du plus loin au plus proche : pour chaque bloc, le flanc, le dessus, puis un trait à ses deux bords. */
  blocs: { flanc: string; dessus: string; bords: string; pont: boolean }[]
  etage: (fraction: number) => Etage
  ombre: string
  /** Place d'une voiture à cette fraction du tour ; hauteur : au-dessus de la piste. */
  point: (fraction: number, hauteur?: number) => Point
  /** La ligne d'arrivée, en travers de la piste. */
  arrivee: string
}

interface Camera { echelle: number; cx: number; cy: number }

function regard({ cap, haut }: Vue, { echelle, cx, cy }: Camera) {
  const [ca, sa, ch, sh] = [Math.cos(cap), Math.sin(cap), Math.cos(haut), Math.sin(haut)]
  return (x: number, y: number, z: number): Point => {
    const [u, v] = [x * ca - y * sa, x * sa + y * ca]
    const loin = RECUL + v * ch - z * sh
    const k = echelle / loin
    return { x: cx + u * k, y: cy - (v * sh + z * ch) * k, echelle: k, loin }
  }
}

/** L'échelle et le centre qui font tenir tout le circuit dans le cadre, quel que soit l'angle. */
export function cadrer(s: Socle, vue: Vue, cadre: Cadre): Camera {
  const voir = regard(vue, { echelle: 1000, cx: 0, cy: 0 })
  const vus = s.X.map((x, i) => voir(x, s.Y[i], s.Z[i]))
  const [a, b] = [Math.min(...vus.map((p) => p.x)), Math.max(...vus.map((p) => p.x))]
  const [c, d] = [Math.min(...vus.map((p) => p.y)), Math.max(...vus.map((p) => p.y))]
  const k = Math.min((cadre.x1 - cadre.x0) / (b - a), (cadre.y1 - cadre.y0) / (d - c))
  return { echelle: 1000 * k, cx: (cadre.x0 + cadre.x1 - (a + b) * k) / 2, cy: (cadre.y0 + cadre.y1 - (c + d) * k) / 2 }
}

/** L'angle de départ : celui qui montre le circuit le plus grand dans ce cadre. */
export function meilleurCap(s: Socle, haut: number, cadre: Cadre): number {
  let [cap, mieux] = [0, 0]
  for (let i = 0; i < 72; i++) {
    const essai = (i * Math.PI) / 36
    const { echelle } = cadrer(s, { cap: essai, haut }, cadre)
    if (echelle > mieux * 1.001) [cap, mieux] = [essai, echelle]
  }
  return cap
}

export function projeter(s: Socle, vue: Vue, camera: Camera): Projection {
  const voir = regard(vue, camera)
  const { X, Y, Z, nx, ny, temps } = s
  const N = X.length
  const [ca, sa] = [Math.cos(vue.cap), Math.sin(vue.cap)]
  // L'ombre tombe toujours du même côté de l'écran, même quand la maquette tourne.
  const [ox, oy] = [OMBRE.dx * ca + OMBRE.dy * sa, -OMBRE.dx * sa + OMBRE.dy * ca]
  const bord = (i: number, c: number): [number, number] => [X[i] + c * nx[i] * DEMI_LARGEUR, Y[i] + c * ny[i] * DEMI_LARGEUR]
  let ombre = ''
  const blocs: { flanc: string; dessus: string; bords: string; pont: boolean; loin: number }[] = []
  for (let debut = 0; debut < N; debut += BLOC) {
    let [flanc, dessus] = ['', '']
    for (let i = debut; i < Math.min(debut + BLOC, N); i++) {
      const j = (i + 1) % N
      const [g0, g1, d0, d1] = [bord(i, 1), bord(j, 1), bord(i, -1), bord(j, -1)]
      dessus += quad(voir(...g0, Z[i]), voir(...g1, Z[j]), voir(...d1, Z[j]), voir(...d0, Z[i]))
      // Un seul flanc se voit : celui qui regarde l'œil. L'autre dépasserait sur les blocs voisins.
      const [a, b] = (nx[i] + nx[j]) * sa + (ny[i] + ny[j]) * ca < 0 ? [g0, g1] : [d0, d1]
      flanc += quad(voir(...a, Z[i]), voir(...b, Z[j]), voir(...b, Z[j] - EPAISSEUR), voir(...a, Z[i] - EPAISSEUR))
      const sol = ([x, y]: [number, number]) => voir(x + ox, y + oy, -EPAISSEUR - 0.02)
      ombre += quad(sol(g0), sol(g1), sol(d1), sol(d0))
    }
    const bords = [1, -1].map((c) => `M${Array.from({ length: Math.min(BLOC, N - debut) + 1 }, (_, k) => (debut + k) % N).map((i) => lettres(voir(...bord(i, c), Z[i]))).join('L')}`).join('')
    const m = Math.min(debut + BLOC / 2, N - 1)
    blocs.push({ flanc, dessus, bords, pont: s.blocsPont.has(debut / BLOC), loin: voir(X[m], Y[m], Z[m]).loin - (Z[m] > PONT.hauteur / 3 ? 0.12 : 0) })
  }
  blocs.sort((a, b) => b.loin - a.loin)
  const [a, b] = [voir(...bord(0, 1), Z[0]), voir(...bord(0, -1), Z[0])]
  /** Le point du tracé juste avant cette fraction du tour, et la part du chemin jusqu'au suivant. */
  const trouver = (fraction: number): [i: number, r: number] => {
    const vise = modulo(fraction, 1)
    let [bas, haut] = [0, N - 1]
    while (bas < haut) {
      const milieu = (bas + haut + 1) >> 1
      if (temps[milieu] <= vise) bas = milieu
      else haut = milieu - 1
    }
    return [bas, (vise - temps[bas]) / (temps[bas + 1] - temps[bas] || 1)]
  }
  return {
    blocs,
    ombre,
    arrivee: `M${lettres(a)}L${lettres(b)}`,
    etage(fraction) {
      const [i] = trouver(fraction)
      if (!s.ponts.length) return 'dessous'
      if (s.blocsPont.has(Math.floor(i / BLOC))) return 'pont'
      const p = s.ponts[0]
      const versOeil = nx[p] * sa + ny[p] * ca < 0 ? 1 : -1
      return ((X[i] - X[p]) * nx[p] + (Y[i] - Y[p]) * ny[p]) * versOeil > DEMI_LARGEUR ? 'devant' : 'dessous'
    },
    point(fraction, hauteur = 0) {
      const [bas, r] = trouver(fraction)
      const j = (bas + 1) % N
      const entre = (v: number[]) => v[bas] + r * (v[j] - v[bas])
      return voir(entre(X), entre(Y), entre(Z) + hauteur)
    },
  }
}

const lettres = (p: Point) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`

/** Un quadrilatère, toujours dans le même sens : sinon deux voisins se creusent l'un l'autre au remplissage. */
function quad(a: Point, b: Point, c: Point, d: Point): string {
  const aire = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x) + (c.x - a.x) * (d.y - a.y) - (c.y - a.y) * (d.x - a.x)
  return `M${(aire < 0 ? [a, d, c, b] : [a, b, c, d]).map(lettres).join('L')}Z`
}

/** Où dessiner un drapeau : son mât va de pied à tete, son rectangle commence en gauche. */
export interface Drapeau { pied: Point; tete: { x: number; y: number }; gauche: number }

const NIVEAUX = 3
const PENTE_MAX = 0.25

/**
 * Hauteur du mât d'après le rang en course : deux voitures qui se suivent n'ont jamais la même, et rien ne bouge tant que personne
 * ne double. Chercher à chaque image une place libre fait sauter chaque drapeau une dizaine de fois par tour.
 */
export const niveau = (rang: number) => modulo(rang, NIVEAUX)

/** mat et largeur en unités du dessin. Le drapeau reste dans la fenêtre ; null quand sa voiture n'y est pas. */
export function drapeau(p: Projection, fraction: number, mat: number, largeur: number, fenetre: Cadre): Drapeau | null {
  const [pied, dessus] = [p.point(fraction), p.point(fraction, 0.1)]
  if (pied.x < fenetre.x0 || pied.x > fenetre.x1 || pied.y < fenetre.y0 || pied.y > fenetre.y1) return null
  // Le mât penche un peu, comme toute verticale vue en perspective ; du dessus, il pointerait n'importe où.
  const pente = (dessus.x - pied.x) / Math.max(pied.y - dessus.y, 0.02 * pied.echelle)
  const penche = Math.min(Math.max(pente, -PENTE_MAX), PENTE_MAX)
  const l = Math.hypot(penche, 1)
  const tete = { x: pied.x + (penche / l) * mat, y: Math.max(pied.y - mat / l, fenetre.y0) }
  return { pied, tete, gauche: Math.min(Math.max(tete.x, fenetre.x0), fenetre.x1 - largeur) }
}

/** Un pas vers la cible, en douceur, quand le rang change ; ms : temps écoulé depuis l'image d'avant. */
export const glisser = (actuel: number, cible: number, ms: number) => cible + (actuel - cible) * Math.exp(-ms / 110)
